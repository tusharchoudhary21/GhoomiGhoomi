from typing import List, Optional
from pydantic import BaseModel, Field


class UserPreferences(BaseModel):
    """Domain model representing user inputs for trip planning."""
    destination: str = Field(..., description="Destination city, region or country")
    duration: int = Field(..., ge=1, le=30, description="Trip duration in days (1 to 30)")
    budget: str = Field("Moderate", description="Budget category (e.g., Budget, Moderate, Luxury)")
    travel_style: str = Field("Relaxed", description="Travel style (e.g., Cultural, Adventure, Relaxed, Family, Fast-paced)")
    interests: List[str] = Field(default_factory=list, description="List of user interests (e.g., History, Food, Hiking, Nightlife)")
    additional_notes: Optional[str] = Field(None, description="Special requests or notes (e.g., Vegetarian, Wheelchair accessible)")


class Activity(BaseModel):
    """Domain model representing a single activity in an itinerary."""
    time: str = Field(..., description="Time of day or specific time slot (e.g. Morning, 10:00 AM, Evening)")
    name: str = Field(..., description="Name of place, attraction or activity")
    description: str = Field(..., description="Detailed description and tips for visiting")
    location: str = Field(..., description="Neighborhood, street address or landmark location")
    estimated_cost: str = Field(..., description="Estimated cost in dual currency: USD ($) and INR (₹) (e.g. $15 / ₹1,250)")


class DayPlan(BaseModel):
    """Domain model representing a single day in the travel itinerary."""
    day_number: int = Field(..., ge=1, description="Day number (1, 2, 3...)")
    theme: str = Field(..., description="Daily theme or title (e.g., Historical Landmarks & Street Food)")
    activities: List[Activity] = Field(..., description="List of scheduled activities for the day")
    meals: List[str] = Field(..., description="Recommended breakfast, lunch, and dinner spots/dishes")
    accommodation_tip: str = Field(..., description="Suggested area or type of hotel for this day")


class Itinerary(BaseModel):
    """Domain model representing the complete travel itinerary response."""
    destination: str = Field(..., description="Destination name")
    duration: int = Field(..., description="Total trip duration in days")
    trip_title: str = Field(..., description="Catchy title for the trip")
    summary: str = Field(..., description="High-level overview of the travel itinerary")
    days: List[DayPlan] = Field(..., description="Day-by-day plan")
    practical_tips: List[str] = Field(..., description="Important local tips (transport, currency, safety, weather)")
    total_estimated_cost: str = Field(..., description="Estimated overall budget range in dual currency: USD ($) and INR (₹) (e.g. $1,200 - $1,800 / ₹1,00,000 - ₹1,50,000)")


class SearchResult(BaseModel):
    """Domain model representing external search context."""
    query: str
    content: str
    source_url: Optional[str] = None
