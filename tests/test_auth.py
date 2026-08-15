import unittest
from unittest.mock import MagicMock, patch
from src.domain.user import User
from src.infrastructure.firebase_auth import FirebaseAuthAdapter
from src.application.auth_manager import AuthManager


class TestUserDomainModel(unittest.TestCase):
    """Test cases for User domain model instantiation and defaults."""

    def test_user_creation(self):
        user = User(
            uid="user-123",
            email="test@example.com",
            display_name="Test User",
            provider="email"
        )
        self.assertEqual(user.uid, "user-123")
        self.assertEqual(user.email, "test@example.com")
        self.assertEqual(user.display_name, "Test User")
        self.assertEqual(user.provider, "email")
        self.assertIsNotNone(user.created_at)


class TestFirebaseAuthAdapterMockMode(unittest.TestCase):
    """Test cases for FirebaseAuthAdapter operating in Local Mock Mode."""

    def setUp(self):
        self.adapter = FirebaseAuthAdapter()
        # Force mock mode for deterministic unit testing
        self.adapter.is_live = False

    def test_sign_up_success(self):
        user = self.adapter.sign_up(
            email="newuser@example.com",
            password="Password123!",
            display_name="New Traveler"
        )
        self.assertEqual(user.email, "newuser@example.com")
        self.assertEqual(user.display_name, "New Traveler")
        self.assertTrue(user.uid.startswith("mock-uid-"))

    def test_sign_up_duplicate_email(self):
        self.adapter.sign_up("duplicate@example.com", "Password123!")
        with self.assertRaises(ValueError) as ctx:
            self.adapter.sign_up("duplicate@example.com", "Password123!")
        self.assertIn("already exists", str(ctx.exception))

    def test_sign_in_demo_user_success(self):
        user = self.adapter.sign_in("demo@ghoomighoomi.com", "Password123!")
        self.assertEqual(user.email, "demo@ghoomighoomi.com")
        self.assertEqual(user.uid, "mock-user-12345")

    def test_sign_in_invalid_credentials(self):
        with self.assertRaises(ValueError) as ctx:
            self.adapter.sign_in("demo@ghoomighoomi.com", "WrongPassword")
        self.assertIn("Invalid email or password", str(ctx.exception))


class TestAuthManager(unittest.TestCase):
    """Test cases for AuthManager session state and business logic."""

    def setUp(self):
        self.mock_auth_service = MagicMock()
        self.auth_manager = AuthManager(auth_service=self.mock_auth_service)

    @patch("streamlit.session_state", {})
    def test_signup_password_mismatch(self):
        with self.assertRaises(ValueError) as ctx:
            self.auth_manager.signup(
                email="test@example.com",
                password="Password123!",
                confirm_password="DifferentPassword"
            )
        self.assertIn("Passwords do not match", str(ctx.exception))

    @patch("streamlit.session_state", {})
    def test_signup_short_password(self):
        with self.assertRaises(ValueError) as ctx:
            self.auth_manager.signup(
                email="test@example.com",
                password="123",
                confirm_password="123"
            )
        self.assertIn("at least 6 characters", str(ctx.exception))

    @patch("streamlit.session_state", {})
    def test_login_success_updates_session_state(self):
        expected_user = User(uid="u1", email="u1@example.com", display_name="User 1")
        self.mock_auth_service.sign_in.return_value = expected_user

        import streamlit as st
        user = self.auth_manager.login("u1@example.com", "Password123!")

        self.assertEqual(user, expected_user)
        self.assertEqual(st.session_state[AuthManager.SESSION_KEY], expected_user)
        self.assertTrue(self.auth_manager.is_authenticated())

    @patch("streamlit.session_state", {})
    def test_logout_clears_session_state(self):
        import streamlit as st
        st.session_state[AuthManager.SESSION_KEY] = User(uid="u1", email="u1@example.com")
        st.session_state["itinerary"] = {"sample": "data"}

        self.auth_manager.logout()

        self.mock_auth_service.sign_out.assert_called_once()
        self.assertIsNone(st.session_state[AuthManager.SESSION_KEY])
        self.assertIsNone(st.session_state["itinerary"])
        self.assertFalse(self.auth_manager.is_authenticated())


if __name__ == "__main__":
    unittest.main()
