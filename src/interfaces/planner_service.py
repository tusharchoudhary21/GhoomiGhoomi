from abc import ABC, abstractmethod
from src.domain.models import UserPreferences, Itinerary


class ITravelPlannerService(ABC):
    """Abstract interface (Port) for Travel Planner application services."""

    @abstractmethod
    def plan_trip(self, preferences: UserPreferences) -> Itinerary:
        """
        Generate a personalized travel itinerary based on user preferences.

        :param preferences: UserPreferences object containing trip criteria
        :return: Structured Itinerary domain object
        """
        pass

    @abstractmethod
    def refine_itinerary(self, current_itinerary: Itinerary, feedback: str) -> Itinerary:
        """
        Refine an existing itinerary based on user feedback.

        :param current_itinerary: Existing Itinerary domain object
        :param feedback: User feedback or modification request
        :return: Updated Itinerary domain object
        """
        pass
