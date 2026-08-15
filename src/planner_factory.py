from src.interfaces.planner_service import ITravelPlannerService
from src.interfaces.auth_service import IAuthService
from src.infrastructure.tavily_search import TavilySearchAdapter
from src.infrastructure.langchain_chains import GeminiItineraryChainAdapter
from src.infrastructure.firebase_auth import FirebaseAuthAdapter
from src.application.travel_planner import TravelPlannerService
from src.application.auth_manager import AuthManager


__all__ = [
    "create_travel_planner_service",
    "create_auth_service",
    "create_auth_manager",
]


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


def create_auth_service() -> IAuthService:
    """Factory function to instantiate FirebaseAuthAdapter."""
    return FirebaseAuthAdapter()


def create_auth_manager() -> AuthManager:
    """Factory function to instantiate AuthManager application service."""
    auth_service = create_auth_service()
    return AuthManager(auth_service=auth_service)
