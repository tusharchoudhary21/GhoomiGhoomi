from src.interfaces.planner_service import ITravelPlannerService
from src.infrastructure.tavily_search import TavilySearchAdapter
from src.infrastructure.langchain_chains import GeminiItineraryChainAdapter
from src.application.travel_planner import TravelPlannerService


def create_travel_planner_service() -> ITravelPlannerService:
    """
    Factory function to instantiate TravelPlannerService with its dependencies.
    Demonstrates Dependency Injection for Clean Architecture.
    """
    search_adapter = TavilySearchAdapter()
    chain_adapter = GeminiItineraryChainAdapter()
    
    return TravelPlannerService(
        search_service=search_adapter,
        chain_adapter=chain_adapter
    )
