from src.interfaces.planner_service import ITravelPlannerService
from src.interfaces.search_service import ISearchService
from src.infrastructure.langchain_chains import GeminiItineraryChainAdapter
from src.domain.models import UserPreferences, Itinerary
from src.logger import get_logger

logger = get_logger("travel_planner_service")


class TravelPlannerService(ITravelPlannerService):
    """
    Application Service orchestrating trip itinerary creation.
    Follows Clean Architecture by accepting interfaces via dependency injection.
    """

    def __init__(
        self,
        search_service: ISearchService,
        chain_adapter: GeminiItineraryChainAdapter
    ):
        self.search_service = search_service
        self.chain_adapter = chain_adapter

    def plan_trip(self, preferences: UserPreferences) -> Itinerary:
        """Executes full itinerary planning pipeline: Search -> Research -> Generation."""
        logger.info(
            "Starting trip planning process",
            extra={
                "destination": preferences.destination,
                "duration": preferences.duration,
                "budget": preferences.budget,
                "travel_style": preferences.travel_style,
            }
        )

        # Step 1: Real-time search query
        query = f"top attractions, hidden gems, food, and travel advice for {preferences.destination}"
        if preferences.interests:
            query += f" focusing on {', '.join(preferences.interests)}"

        search_results = self.search_service.search(query=query, max_results=5)

        # Step 2: Summarize research
        research_notes = self.chain_adapter.summarize_research(
            preferences=preferences,
            search_results=search_results
        )

        # Step 3: Generate structured itinerary
        itinerary = self.chain_adapter.generate_itinerary(
            preferences=preferences,
            research_notes=research_notes
        )

        logger.info("Trip planning completed successfully", extra={"destination": preferences.destination})
        return itinerary

    def refine_itinerary(self, current_itinerary: Itinerary, feedback: str) -> Itinerary:
        """Refines existing itinerary with user input."""
        logger.info("Executing itinerary refinement", extra={"destination": current_itinerary.destination})
        return self.chain_adapter.refine_itinerary(
            current_itinerary=current_itinerary,
            feedback=feedback
        )
