from typing import List

try:
    from tavily import TavilyClient
    TAVILY_AVAILABLE = True
except ImportError:
    TavilyClient = None
    TAVILY_AVAILABLE = False


from src.interfaces.search_service import ISearchService
from src.domain.models import SearchResult
from src.config import settings
from src.logger import get_logger

logger = get_logger("tavily_search")


class TavilySearchAdapter(ISearchService):
    """Concrete implementation of ISearchService using Tavily Search API."""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.TAVILY_API_KEY
        if self.api_key and TAVILY_AVAILABLE:
            try:
                self.client = TavilyClient(api_key=self.api_key)
            except Exception as e:
                logger.error("Failed to initialize TavilyClient", extra={"error": str(e)})
                self.client = None
        else:
            if not TAVILY_AVAILABLE:
                logger.warning("tavily package not installed in environment. Operating in fallback mode.")
            else:
                logger.warning("Tavily API key not provided. Operating in fallback mode.")
            self.client = None


    def search(self, query: str, max_results: int = 5) -> List[SearchResult]:
        """Performs search via Tavily API with graceful error handling and fallbacks."""
        logger.info("Executing web search", extra={"query": query, "max_results": max_results})

        if not self.client:
            logger.warning("Tavily client unavailable. Returning fallback search response.")
            return [
                SearchResult(
                    query=query,
                    content=f"Popular attractions, top dining spots, travel tips, and transport options for '{query}'.",
                    source_url="https://travel-knowledge-base.local"
                )
            ]

        try:
            response = self.client.search(query=query, max_results=max_results, search_depth="basic")
            results = []
            for item in response.get("results", []):
                results.append(
                    SearchResult(
                        query=query,
                        content=item.get("content", ""),
                        source_url=item.get("url")
                    )
                )
            logger.info("Search executed successfully", extra={"count": len(results)})
            return results
        except Exception as e:
            logger.error("Error during Tavily search execution", extra={"query": query, "error": str(e)})
            return [
                SearchResult(
                    query=query,
                    content=f"General travel information and attractions guide for {query}.",
                    source_url=None
                )
            ]
