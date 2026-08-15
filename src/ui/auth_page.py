import streamlit as st
from src.application.auth_manager import AuthManager


def render_auth_page(auth_manager: AuthManager):
    """
    Render the Login / Sign-Up authentication page with tabbed forms.
    Styled cleanly to fit Ghoomi Ghoomi's dark glassmorphism aesthetic.
    """
    # Header Banner
    st.markdown(
        """
        <div style="text-align: center; margin-top: 1rem; margin-bottom: 2rem;">
            <h1 style="
                font-family: 'Inter', sans-serif;
                background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-size: 3.2rem;
                font-weight: 800;
                margin-bottom: 0.5rem;
            ">Ghoomi Ghoomi ✈️</h1>
            <p style="color: #A0AAB8; font-size: 1.15rem;">
                Your AI Travel Concierge — Sign in to plan personalized travel itineraries
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Center card container
    col_left, col_center, col_right = st.columns([1, 2, 1])

    with col_center:
        st.markdown(
            """
            <div style="
                background-color: #1E222D;
                border: 1px solid #2D3241;
                border-radius: 16px;
                padding: 1.5rem;
                box-shadow: 0 10px 30px rgba(0,0,0,0.5);
            ">
            """,
            unsafe_allow_html=True
        )

        tab_login, tab_signup = st.tabs(["🔒 Log In", "✨ Sign Up"])

        # TAB 1: LOG IN FORM
        with tab_login:
            st.markdown("<h3 style='margin-bottom: 1rem; color: #FAFAFA;'>Welcome Back!</h3>", unsafe_allow_html=True)
            
            with st.form("login_form", clear_on_submit=False):
                login_email = st.text_input(
                    "Email Address",
                    placeholder="e.g. traveler@example.com",
                    key="login_email_input"
                )
                login_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    key="login_password_input"
                )

                col_btn, col_demo = st.columns([1, 1])
                with col_btn:
                    login_submitted = st.form_submit_button("🚀 Log In", use_container_width=True)
                with col_demo:
                    demo_submitted = st.form_submit_button("⚡ Quick Demo Access", use_container_width=True)

                if login_submitted:
                    try:
                        auth_manager.login(login_email, login_password)
                        st.success("Successfully logged in! Directing to travel planner...")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))
                    except Exception as e:
                        st.error(f"Authentication failed: {e}")

                if demo_submitted:
                    try:
                        auth_manager.login("demo@ghoomighoomi.com", "Password123!")
                        st.success("Welcome Demo User! Directing to travel planner...")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Demo login failed: {e}")

        # TAB 2: SIGN UP FORM
        with tab_signup:
            st.markdown("<h3 style='margin-bottom: 1rem; color: #FAFAFA;'>Create New Account</h3>", unsafe_allow_html=True)

            with st.form("signup_form", clear_on_submit=False):
                signup_name = st.text_input(
                    "Full Name / Display Name",
                    placeholder="e.g. Alex Rivera",
                    key="signup_name_input"
                )
                signup_email = st.text_input(
                    "Email Address",
                    placeholder="e.g. traveler@example.com",
                    key="signup_email_input"
                )
                signup_password = st.text_input(
                    "Create Password",
                    type="password",
                    placeholder="At least 6 characters",
                    key="signup_password_input"
                )
                signup_confirm = st.text_input(
                    "Confirm Password",
                    type="password",
                    placeholder="Re-type password",
                    key="signup_confirm_input"
                )

                signup_submitted = st.form_submit_button("✨ Create Account", use_container_width=True)

                if signup_submitted:
                    try:
                        auth_manager.signup(
                            email=signup_email,
                            password=signup_password,
                            confirm_password=signup_confirm,
                            display_name=signup_name
                        )
                        st.success("Account created successfully! Welcome to Ghoomi Ghoomi 🎉")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))
                    except Exception as e:
                        st.error(f"Account creation failed: {e}")

        st.markdown("</div>", unsafe_allow_html=True)
