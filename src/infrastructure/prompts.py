try:
    from langchain_core.prompts import PromptTemplate
except ImportError:
    try:
        from langchain.prompts import PromptTemplate
    except ImportError:
        # Dummy PromptTemplate class fallback for offline/dependency-free testing
        class PromptTemplate:
            def __init__(self, input_variables, template):
                self.input_variables = input_variables
                self.template = template

            def format(self, **kwargs):
                return self.template.format(**kwargs)

            def invoke(self, kwargs):
                class DummyPromptValue:
                    def __init__(self, text):
                        self.text = text
                        self.content = text
                    def __str__(self):
                        return self.text
                return DummyPromptValue(self.template.format(**kwargs))

            def __or__(self, other):
                class DummyRunnable:
                    def __init__(self, prompt, next_op):
                        self.prompt = prompt
                        self.next_op = next_op
                    def invoke(self, kwargs):
                        formatted = self.prompt.format(**kwargs)
                        if hasattr(self.next_op, "invoke"):
                            return self.next_op.invoke(formatted)
                        return formatted
                return DummyRunnable(self, other)


# Prompt for step 1: Destination Research
RESEARCH_PROMPT_TEMPLATE = PromptTemplate(
    input_variables=["destination", "duration", "interests", "search_context"],
    template="""
You are an expert travel researcher. Analyze the destination and search context provided to produce key travel insights.

Destination: {destination}
Trip Duration: {duration} days
User Interests: {interests}

Real-Time Web Search Context:
{search_context}

Please summarize:
1. Top attractions and hidden gems relevant to the user's interests.
2. Recommended neighborhoods for staying and exploring.
3. Local food specialties and top food hubs.
4. Logistics, weather considerations, and local transport options.

Provide concise, structured research notes.
"""
)

# Prompt for step 2: Detailed Itinerary Generation
ITINERARY_PROMPT_TEMPLATE = PromptTemplate(
    input_variables=["destination", "duration", "budget", "travel_style", "interests", "notes", "research_notes"],
    template="""
You are an expert AI Travel Concierge named 'Ghoomi Ghoomi'.
Create a highly detailed, engaging, and realistic day-by-day travel itinerary based on the user's criteria and research notes.

Trip Details:
- Destination: {destination}
- Duration: {duration} days
- Budget Category: {budget}
- Travel Style: {travel_style}
- Interests: {interests}
- Special Notes / Constraints: {notes}

Research Insights:
{research_notes}

Instructions:
1. Generate an itinerary for EXACTLY {duration} days (Day 1 to Day {duration}).
2. Provide a creative trip title and a welcoming summary.
3. For each day, include:
   - A thematic title for the day.
   - Morning, Afternoon, and Evening activities with realistic times, locations, descriptions, and estimated costs.
   - Meal recommendations (Breakfast, Lunch, Dinner).
   - Accommodation area/hotel style advice.
4. Provide practical local travel tips (transport, currency exchange, safety, cultural etiquette).
5. ALWAYS provide cost estimates and total budget ranges in DUAL CURRENCY format: BOTH USD ($) and INR (₹).
   - Example activity cost: "$20 / ₹1,650"
   - Example total estimated cost: "$1,500 - $2,500 / ₹1,25,000 - ₹2,00,000"

Ensure all fields conform strictly to the requested schema.
"""
)

# Prompt for step 3: Itinerary Refinement
REFINEMENT_PROMPT_TEMPLATE = PromptTemplate(
    input_variables=["current_itinerary", "user_feedback"],
    template="""
You are 'Ghoomi Ghoomi', an AI Travel Concierge.
The user wants to refine their existing travel itinerary.

Current Itinerary:
{current_itinerary}

User Requested Changes:
{user_feedback}

Modify the itinerary according to the user's request while maintaining structural consistency, realistic travel times, and high quality.
Return the updated complete itinerary.
"""
)
