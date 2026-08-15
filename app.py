import json
import streamlit as st
from src.domain.models import UserPreferences, Itinerary
from src.planner_factory import create_travel_planner_service, create_auth_manager
from src.ui.auth_page import render_auth_page
from src.utils.pdf_generator import generate_itinerary_pdf
from src.logger import get_logger


logger = get_logger("streamlit_app")

# Streamlit Page Configuration
st.set_page_config(
    page_title="Ghoomi Ghoomi — AI Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS styling for visual excellence
st.markdown("""
<style>
    /* Modern Glassmorphism & UI Accents */
    .stApp {
        background-color: #0E1117;
    }
    .main-header {
        font-family: 'Inter', sans-serif;
        background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #A0AAB8;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .card-box {
        background-color: #1E222D;
        border: 1px solid #2D3241;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.2rem;
    }
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 16px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-right: 8px;
        background-color: #FF6B6B22;
        color: #FF6B6B;
        border: 1px solid #FF6B6B44;
    }
    .time-chip {
        color: #FF8E53;
        font-weight: 700;
        font-size: 0.95rem;
    }
    .activity-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #FAFAFA;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize Streamlit session state keys."""
    if "itinerary" not in st.session_state:
        st.session_state["itinerary"] = None
    if "is_loading" not in st.session_state:
        st.session_state["is_loading"] = False


def render_sidebar(auth_manager) -> tuple[UserPreferences, bool]:
    """Render sidebar user status, inputs and return UserPreferences model + submit flag."""
    user = auth_manager.get_current_user()
    
    # User Profile Header in Sidebar
    if user:
        st.sidebar.markdown(
            f"""
            <div style="
                background-color: #1E222D;
                border: 1px solid #2D3241;
                border-radius: 10px;
                padding: 10px 14px;
                margin-bottom: 1rem;
            ">
                <div style="color: #A0AAB8; font-size: 0.8rem;">LOGGED IN AS</div>
                <div style="color: #FAFAFA; font-weight: 700; font-size: 1rem; text-overflow: ellipsis; overflow: hidden; white-space: nowrap;">
                    👤 {user.display_name or user.email}
                </div>
                <div style="color: #FF8E53; font-size: 0.75rem;">{user.email}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.sidebar.button("🚪 Log Out", use_container_width=True):
            auth_manager.logout()
            st.rerun()

        st.sidebar.divider()

    st.sidebar.markdown("## 🧭 Trip Details")


    destination = st.sidebar.text_input(
        "Destination",
        placeholder="e.g. Tokyo, Paris, Jaipur, Bali",
        help="Enter the city, region, or country you want to explore."
    )

    duration = st.sidebar.slider(
        "Duration (Days)",
        min_value=1,
        max_value=30,
        value=5,
        help="Select trip length up to 30 days (extended vacation & digital nomad trips supported)."
    )

    budget = st.sidebar.selectbox(
        "Budget Level",
        options=["Budget", "Moderate", "Luxury"],
        index=1
    )

    travel_style = st.sidebar.selectbox(
        "Travel Style",
        options=["Relaxed", "Cultural", "Adventure", "Family", "Fast-paced"],
        index=1
    )

    interests = st.sidebar.multiselect(
        "Interests & Preferences",
        options=[
            "Food & Dining",
            "Historical Sites",
            "Nature & Outdoors",
            "Art & Museums",
            "Nightlife & Bars",
            "Shopping",
            "Local Culture",
            "Photography"
        ],
        default=["Food & Dining", "Historical Sites"]
    )

    additional_notes = st.sidebar.text_area(
        "Special Requests / Dietary",
        placeholder="e.g. Vegetarian food options, easy walking pace, kid-friendly",
        height=80
    )

    submit_button = st.sidebar.button("✨ Generate Itinerary", use_container_width=True)

    prefs = UserPreferences(
        destination=destination.strip(),
        duration=duration,
        budget=budget,
        travel_style=travel_style,
        interests=interests,
        additional_notes=additional_notes.strip() if additional_notes else None
    )

    return prefs, submit_button


def format_itinerary_as_text(itinerary: Itinerary) -> str:
    """Format full itinerary into clean plain text for copying."""
    text = f"🌟 {itinerary.trip_title.upper()}\n"
    text += f"Destination: {itinerary.destination} | Duration: {itinerary.duration} Days\n"
    text += f"Estimated Budget: {itinerary.total_estimated_cost}\n\n"
    text += f"OVERVIEW:\n{itinerary.summary}\n\n"
    text += "=" * 50 + "\n\n"

    for day in itinerary.days:
        text += f"DAY {day.day_number}: {day.theme.upper()}\n"
        for act in day.activities:
            text += f"• [{act.time}] {act.name} ({act.location})\n"
            text += f"  Description: {act.description}\n"
            text += f"  Est. Cost: {act.estimated_cost}\n"
        text += f"• Meals: {', '.join(day.meals)}\n"
        text += f"• Accommodation Tip: {day.accommodation_tip}\n\n"

    text += "=" * 50 + "\n\n"
    text += "PRACTICAL LOCAL TIPS:\n"
    for tip in itinerary.practical_tips:
        text += f"• {tip}\n"
    return text


def display_itinerary(itinerary: Itinerary):
    """Render structured itinerary visually in Streamlit main view."""
    # Header Title
    st.markdown(f"# 🌟 {itinerary.trip_title}")
    
    # Meta Badges & Top Action Toolbar
    col_meta, col_pdf, col_copy = st.columns([3, 1.5, 1.5])
    
    with col_meta:
        st.markdown(
            f"""
            <div>
                <span class="badge">📍 {itinerary.destination}</span>
                <span class="badge">⏱️ {itinerary.duration} Days</span>
                <span class="badge">💰 Est: {itinerary.total_estimated_cost}</span>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with col_pdf:
        try:
            pdf_data = generate_itinerary_pdf(itinerary)
            st.download_button(
                label="📄 Download PDF",
                data=pdf_data,
                file_name=f"{itinerary.destination.lower().replace(' ', '_')}_itinerary.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"PDF Error: {e}")

    with col_copy:
        with st.popover("📋 Copy Text Itinerary", use_container_width=True):
            st.caption("Click the copy icon on the top right of the box below to copy full itinerary:")
            st.code(format_itinerary_as_text(itinerary), language="text")

    st.write("")

    # Summary
    st.markdown(f"**Overview:** {itinerary.summary}")
    st.divider()

    # Day-by-Day Accordion Plan
    st.markdown("### 📅 Day-by-Day Plan")

    for day in itinerary.days:
        with st.expander(f"Day {day.day_number}: {day.theme}", expanded=(day.day_number == 1)):
            for act in day.activities:
                col1, col2 = st.columns([1, 4])
                with col1:
                    st.markdown(f"<span class='time-chip'>⏰ {act.time}</span>", unsafe_allow_html=True)
                    st.caption(f"📍 {act.location}")
                with col2:
                    st.markdown(f"<span class='activity-title'>{act.name}</span>", unsafe_allow_html=True)
                    st.write(act.description)
                    st.caption(f"💵 Est. Cost: {act.estimated_cost}")
                st.markdown("<hr style='margin:8px 0; border-color:#2D3241;'>", unsafe_allow_html=True)

            # Meals & Accommodation Tips
            st.markdown("**🍽️ Recommended Meals:**")
            for meal in day.meals:
                st.markdown(f"- {meal}")
            
            st.markdown(f"**🏨 Stay Advice:** {day.accommodation_tip}")

    st.divider()

    # Practical Local Tips
    st.markdown("### 💡 Practical Local Tips")
    for tip in itinerary.practical_tips:
        st.markdown(f"- {tip}")


def main():
    init_session_state()

    auth_manager = create_auth_manager()

    # Auth Gate: Render Login/Sign-Up if user is not authenticated
    if not auth_manager.is_authenticated():
        render_auth_page(auth_manager)
        return

    # Header for Authenticated Users
    st.markdown("<h1 class='main-header'>Ghoomi Ghoomi ✈️</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>AI-Powered Personal Travel Concierge — Tailored itineraries in seconds</p>", unsafe_allow_html=True)

    # Sidebar
    preferences, submit_clicked = render_sidebar(auth_manager)

    # Create Planner Service via DI Factory
    planner_service = create_travel_planner_service()

    if submit_clicked:
        if not preferences.destination:
            st.warning("Please enter a destination to start planning your trip!")
        else:
            with st.spinner(f"🔍 Researching and crafting your personalized itinerary for {preferences.destination}..."):
                try:
                    itinerary = planner_service.plan_trip(preferences)
                    st.session_state["itinerary"] = itinerary
                    st.success("Itinerary generated successfully!")
                except Exception as e:
                    logger.error("Failed to generate itinerary in Streamlit app", extra={"error": str(e)})
                    st.error(f"Failed to generate itinerary. Error details: {e}")

    # Display Active Itinerary
    if st.session_state["itinerary"]:
        display_itinerary(st.session_state["itinerary"])

        # Refinement Form
        st.divider()
        st.markdown("### 💬 Refine Your Itinerary")
        user_feedback = st.text_input(
            "Want to adjust something?",
            placeholder="e.g. Add more food tours on Day 2, or make Day 1 afternoon more relaxed"
        )
        if st.button("🔄 Apply Refinement"):
            if user_feedback:
                with st.spinner("Updating your itinerary..."):
                    try:
                        updated_itinerary = planner_service.refine_itinerary(
                            current_itinerary=st.session_state["itinerary"],
                            feedback=user_feedback
                        )
                        st.session_state["itinerary"] = updated_itinerary
                        st.rerun()
                    except Exception as e:
                        st.error(f"Refinement error: {e}")


if __name__ == "__main__":
    main()
