from typing import Optional, Dict, Any
from src.domain.user import User
from src.interfaces.auth_service import IAuthService
from src.logger import get_logger

logger = get_logger("auth_manager")


class AuthManager:
    """
    Application Service layer for Authentication.
    Manages user login/signup/logout business operations and session state binding.
    """

    SESSION_KEY = "user"

    def __init__(self, auth_service: IAuthService, session_store: Optional[Dict[str, Any]] = None):
        self.auth_service = auth_service
        self._session_store = session_store

    @property
    def session(self) -> Dict[str, Any]:
        """Dynamically resolve session store (custom dict or Streamlit session state)."""
        if self._session_store is not None:
            return self._session_store
        try:
            import streamlit as st
            return st.session_state
        except (ImportError, RuntimeError):
            return {}

    def get_current_user(self) -> Optional[User]:
        """Retrieve active user from session state."""
        return self.session.get(self.SESSION_KEY)

    def is_authenticated(self) -> bool:
        """Check if a valid user is currently logged in."""
        user = self.get_current_user()
        return user is not None and bool(user.uid)

    def login(self, email: str, password: str) -> User:
        """
        Log in user and persist to session state.

        :param email: User email
        :param password: User password
        :return: Authenticated User object
        """
        if not email or not password:
            raise ValueError("Please provide both email address and password.")

        user = self.auth_service.sign_in(email=email, password=password)
        self.session[self.SESSION_KEY] = user
        logger.info(f"AuthManager: User {user.email} logged in successfully.")
        return user

    def signup(self, email: str, password: str, confirm_password: str, display_name: Optional[str] = None) -> User:
        """
        Sign up a new user, validate password match, and log in.

        :param email: User email address
        :param password: Password
        :param confirm_password: Confirmation password matching check
        :param display_name: Optional display name
        :return: Newly created User object
        """
        if not email or not password:
            raise ValueError("Email and password are required fields.")
        
        if password != confirm_password:
            raise ValueError("Passwords do not match. Please verify and try again.")
        
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters long.")

        user = self.auth_service.sign_up(email=email, password=password, display_name=display_name)
        self.session[self.SESSION_KEY] = user
        logger.info(f"AuthManager: User {user.email} registered successfully.")
        return user

    def logout(self) -> None:
        """Clear active user session."""
        user = self.get_current_user()
        if user:
            logger.info(f"AuthManager: User {user.email} logging out.")
        self.auth_service.sign_out()
        self.session[self.SESSION_KEY] = None
        # Also clear active itinerary session when logging out
        if "itinerary" in self.session:
            self.session["itinerary"] = None
