import unittest
from src.domain.models import UserPreferences, Activity, DayPlan, Itinerary, SearchResult
from src.interfaces.search_service import ISearchService
from src.infrastructure.tavily_search import TavilySearchAdapter
from src.application.travel_planner import TravelPlannerService
from src.planner_factory import create_travel_planner_service


class MockSearchAdapter(ISearchService):
    """Mock search service for isolated unit testing."""

    def search(self, query: str, max_results: int = 5):
        return [
            SearchResult(
                query=query,
                content="Mocked search data for testing attractions.",
                source_url="https://mock-test.local"
            )
        ]


class MockChainAdapter:
    """Mock chain adapter for testing application service without live LLM calls."""

    def summarize_research(self, preferences: UserPreferences, search_results):
        return "Mock research summary of sights, food, and culture."

    def generate_itinerary(self, preferences: UserPreferences, research_notes: str) -> Itinerary:
        return Itinerary(
            destination=preferences.destination,
            duration=preferences.duration,
            trip_title=f"Sample {preferences.duration}-Day Trip to {preferences.destination}",
            summary="A mock itinerary overview.",
            days=[
                DayPlan(
                    day_number=1,
                    theme="Exploring Sights",
                    activities=[
                        Activity(
                            time="Morning",
                            name="City Tour",
                            description="Guided walk around historic center",
                            location="Downtown",
                            estimated_cost="$20 / ₹1,650"
                        )
                    ],
                    meals=["Breakfast: Cafe", "Lunch: Bistro", "Dinner: Local Restaurant"],
                    accommodation_tip="Stay near city center"
                )
            ],
            practical_tips=["Use local subway", "Carry cash"],
            total_estimated_cost="$150 - $300 / ₹12,500 - ₹25,000"
        )

    def refine_itinerary(self, current_itinerary: Itinerary, feedback: str) -> Itinerary:
        current_itinerary.summary += f" (Refined with: {feedback})"
        return current_itinerary


class TestGhoomiGhoomiPhase1(unittest.TestCase):

    def test_user_preferences_validation(self):
        """Verify domain model UserPreferences validates attributes up to 30 days."""
        prefs = UserPreferences(
            destination="Kyoto",
            duration=30,
            budget="Luxury",
            travel_style="Cultural",
            interests=["Temples", "Tea Ceremony"]
        )
        self.assertEqual(prefs.destination, "Kyoto")
        self.assertEqual(prefs.duration, 30)
        self.assertEqual(len(prefs.interests), 2)

    def test_search_adapter_fallback(self):
        """Verify TavilySearchAdapter returns fallback result when API key is missing."""
        adapter = TavilySearchAdapter(api_key="")
        results = adapter.search("Rome", max_results=3)
        self.assertGreaterEqual(len(results), 1)
        self.assertIn("Rome", results[0].query)

    def test_travel_planner_service_with_mocks(self):
        """Verify TravelPlannerService orchestrates search and chain using DIP mock objects."""
        mock_search = MockSearchAdapter()
        mock_chain = MockChainAdapter()
        service = TravelPlannerService(search_service=mock_search, chain_adapter=mock_chain)

        prefs = UserPreferences(
            destination="Paris",
            duration=3,
            budget="Moderate",
            travel_style="Relaxed",
            interests=["Louvre", "Eiffel Tower"]
        )

        itinerary = service.plan_trip(prefs)
        self.assertEqual(itinerary.destination, "Paris")
        self.assertEqual(itinerary.duration, 3)
        self.assertEqual(len(itinerary.days), 1)
        self.assertEqual(itinerary.days[0].activities[0].name, "City Tour")

    def test_planner_factory_instantiation(self):
        """Verify planner_factory successfully instantiates the TravelPlannerService."""
        service = create_travel_planner_service()
        self.assertIsNotNone(service)
        self.assertIsInstance(service, TravelPlannerService)


if __name__ == "__main__":
    unittest.main()

