from typing import List, Dict, Any

try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    LANGCHAIN_GEMINI_AVAILABLE = True
except ImportError:
    ChatGoogleGenerativeAI = None
    LANGCHAIN_GEMINI_AVAILABLE = False


from src.config import settings
from src.domain.models import UserPreferences, Itinerary, SearchResult
from src.infrastructure.prompts import (
    RESEARCH_PROMPT_TEMPLATE,
    ITINERARY_PROMPT_TEMPLATE,
    REFINEMENT_PROMPT_TEMPLATE,
)
from src.logger import get_logger

logger = get_logger("langchain_chains")


class GeminiItineraryChainAdapter:
    """Adapter class wrapping LangChain Gemini LLM chain interactions."""

    def __init__(self, api_key: str = None, model_name: str = None, temperature: float = None):
        self.api_key = api_key or settings.GOOGLE_API_KEY
        self.model_name = model_name or settings.MODEL_NAME
        self.temperature = temperature if temperature is not None else settings.TEMPERATURE

        if not self.api_key or not LANGCHAIN_GEMINI_AVAILABLE:
            if not LANGCHAIN_GEMINI_AVAILABLE:
                logger.warning("langchain_google_genai package not installed in environment.")
            else:
                logger.warning("Google API key is missing. Gemini LLM calls will fail if invoked.")
            self.llm = None
        else:
            try:
                # Initialize Gemini chat model
                self.llm = ChatGoogleGenerativeAI(
                    google_api_key=self.api_key,
                    model=self.model_name,
                    temperature=self.temperature,
                )
                logger.info("Initialized Gemini Chat LLM", extra={"model": self.model_name})
            except Exception as e:
                logger.error("Failed to initialize ChatGoogleGenerativeAI", extra={"error": str(e)})
                self.llm = None


    def summarize_research(self, preferences: UserPreferences, search_results: List[SearchResult]) -> str:
        """Runs the research prompt to combine user interests and search context."""
        logger.info("Summarizing travel research context", extra={"destination": preferences.destination})
        
        search_context_text = "\n\n".join(
            [f"Source ({res.source_url or 'N/A'}):\n{res.content}" for res in search_results]
        ) if search_results else "No external search context available."

        if not self.llm:
            return f"Basic research summary for {preferences.destination} covering top sights, food, and culture."

        try:
            prompt_input = {
                "destination": preferences.destination,
                "duration": str(preferences.duration),
                "interests": ", ".join(preferences.interests) if preferences.interests else "General sightseeing",
                "search_context": search_context_text,
            }
            chain = RESEARCH_PROMPT_TEMPLATE | self.llm
            response = chain.invoke(prompt_input)
            return response.content if hasattr(response, "content") else str(response)
        except Exception as e:
            logger.error("Failed during research summary generation", extra={"error": str(e)})
            return f"General research summary for {preferences.destination}."

    def generate_itinerary(self, preferences: UserPreferences, research_notes: str) -> Itinerary:
        """Generates structured Itinerary using Gemini with structured output validation."""
        logger.info("Generating structured itinerary", extra={"destination": preferences.destination})

        if not self.llm:
            raise RuntimeError("Google API Key not set. Cannot generate itinerary without LLM initialization.")

        # Bind Pydantic model for structured output validation
        structured_llm = self.llm.with_structured_output(Itinerary)
        chain = ITINERARY_PROMPT_TEMPLATE | structured_llm

        prompt_input = {
            "destination": preferences.destination,
            "duration": preferences.duration,
            "budget": preferences.budget,
            "travel_style": preferences.travel_style,
            "interests": ", ".join(preferences.interests) if preferences.interests else "General Sightseeing",
            "notes": preferences.additional_notes or "None",
            "research_notes": research_notes,
        }

        try:
            result = chain.invoke(prompt_input)
            logger.info("Successfully generated structured itinerary", extra={"destination": preferences.destination})
            return result
        except Exception as e:
            logger.error("Failed to generate structured itinerary", extra={"error": str(e)})
            raise e

    def refine_itinerary(self, current_itinerary: Itinerary, feedback: str) -> Itinerary:
        """Refines existing Itinerary with user feedback."""
        logger.info("Refining itinerary with user feedback", extra={"destination": current_itinerary.destination})

        if not self.llm:
            raise RuntimeError("Google API Key not set.")

        structured_llm = self.llm.with_structured_output(Itinerary)
        chain = REFINEMENT_PROMPT_TEMPLATE | structured_llm

        prompt_input = {
            "current_itinerary": current_itinerary.model_dump_json(indent=2),
            "user_feedback": feedback,
        }

        try:
            result = chain.invoke(prompt_input)
            logger.info("Successfully refined itinerary", extra={"destination": current_itinerary.destination})
            return result
        except Exception as e:
            logger.error("Failed to refine itinerary", extra={"error": str(e)})
            raise e
