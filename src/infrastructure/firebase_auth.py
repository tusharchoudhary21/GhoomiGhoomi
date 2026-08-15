import requests
from typing import Optional
from src.domain.user import User
from src.interfaces.auth_service import IAuthService
from src.config import settings
from src.logger import get_logger

logger = get_logger("firebase_auth")


class FirebaseAuthAdapter(IAuthService):
    """
    Firebase Authentication Adapter implementing IAuthService.
    Communicates directly with Firebase Identity Toolkit REST API.
    Operates in Mock Mode if FIREBASE_API_KEY is not configured, ensuring seamless local developer workflow.
    """

    IDENTITY_TOOLKIT_URL = "https://identitytoolkit.googleapis.com/v1/accounts"

    def __init__(self):
        self.api_key = settings.FIREBASE_API_KEY
        self.is_live = bool(self.api_key and self.api_key.strip() != "" and not self.api_key.startswith("your_"))
        
        # Local mock database for development when live Firebase API key is absent
        self._mock_users = {
            "demo@ghoomighoomi.com": {
                "password": "Password123!",
                "user": User(
                    uid="mock-user-12345",
                    email="demo@ghoomighoomi.com",
                    display_name="Demo Traveler",
                    provider="email"
                )
            }
        }

        if not self.is_live:
            logger.info("FIREBASE_API_KEY not set. FirebaseAuthAdapter running in Local Mock Mode.")
        else:
            logger.info("FirebaseAuthAdapter initialized in Live Firebase REST Mode.")

    def sign_up(self, email: str, password: str, display_name: Optional[str] = None) -> User:
        """Create new user account."""
        email_clean = email.strip().lower()

        if not self.is_live:
            logger.info(f"[Mock Mode] Processing sign_up for email: {email_clean}")
            if email_clean in self._mock_users:
                raise ValueError("An account with this email address already exists.")
            
            new_uid = f"mock-uid-{hash(email_clean) % 1000000}"
            user = User(
                uid=new_uid,
                email=email_clean,
                display_name=display_name.strip() if display_name else email_clean.split("@")[0].title(),
                provider="email"
            )
            self._mock_users[email_clean] = {
                "password": password,
                "user": user
            }
            logger.info(f"[Mock Mode] Account created successfully for {email_clean}")
            return user

        # Live Firebase Identity Toolkit API Call
        url = f"{self.IDENTITY_TOOLKIT_URL}:signUp?key={self.api_key}"
        payload = {
            "email": email_clean,
            "password": password,
            "returnSecureToken": True
        }
        
        response = requests.post(url, json=payload)
        data = response.json()

        if response.status_code != 200 or "error" in data:
            error_msg = data.get("error", {}).get("message", "Sign up failed")
            if "EMAIL_EXISTS" in error_msg:
                raise ValueError("An account with this email address already exists.")
            elif "WEAK_PASSWORD" in error_msg:
                raise ValueError("Password must be at least 6 characters long.")
            elif "INVALID_EMAIL" in error_msg:
                raise ValueError("Invalid email format.")
            else:
                raise ValueError(f"Sign up error: {error_msg}")

        uid = data.get("localId")
        
        # If display name provided, update user profile via updateProfile REST endpoint
        if display_name:
            self._update_profile(data.get("idToken"), display_name)

        user = User(
            uid=uid,
            email=email_clean,
            display_name=display_name or email_clean.split("@")[0].title(),
            provider="email"
        )
        logger.info(f"Live Firebase user account created: {user.uid}")
        return user

    def sign_in(self, email: str, password: str) -> User:
        """Authenticate existing user with email and password."""
        email_clean = email.strip().lower()

        if not self.is_live:
            logger.info(f"[Mock Mode] Processing sign_in for email: {email_clean}")
            record = self._mock_users.get(email_clean)
            if not record or record["password"] != password:
                raise ValueError("Invalid email or password. Please try again.")
            logger.info(f"[Mock Mode] User authenticated successfully: {email_clean}")
            return record["user"]

        # Live Firebase Identity Toolkit REST Call
        url = f"{self.IDENTITY_TOOLKIT_URL}:signInWithPassword?key={self.api_key}"
        payload = {
            "email": email_clean,
            "password": password,
            "returnSecureToken": True
        }

        response = requests.post(url, json=payload)
        data = response.json()

        if response.status_code != 200 or "error" in data:
            error_msg = data.get("error", {}).get("message", "Authentication failed")
            if "EMAIL_NOT_FOUND" in error_msg or "INVALID_PASSWORD" in error_msg or "INVALID_LOGIN_CREDENTIALS" in error_msg:
                raise ValueError("Invalid email or password. Please check your credentials.")
            elif "USER_DISABLED" in error_msg:
                raise ValueError("This user account has been disabled.")
            else:
                raise ValueError(f"Login error: {error_msg}")

        uid = data.get("localId")
        display_name = data.get("displayName") or email_clean.split("@")[0].title()

        user = User(
            uid=uid,
            email=email_clean,
            display_name=display_name,
            provider="email"
        )
        logger.info(f"Live Firebase user logged in: {user.uid}")
        return user

    def verify_id_token(self, id_token: str) -> User:
        """Verify Firebase ID token (e.g. from Google OAuth popup flow)."""
        if not self.is_live:
            logger.info("[Mock Mode] Verifying mock token")
            return User(
                uid="google-mock-123",
                email="google.user@example.com",
                display_name="Google User",
                provider="google.com"
            )

        try:
            import firebase_admin.auth
            decoded_token = firebase_admin.auth.verify_id_token(id_token)
            uid = decoded_token.get("uid")
            email = decoded_token.get("email", "")
            name = decoded_token.get("name") or email.split("@")[0].title()
            picture = decoded_token.get("picture")

            return User(
                uid=uid,
                email=email,
                display_name=name,
                photo_url=picture,
                provider=decoded_token.get("firebase", {}).get("sign_in_provider", "google.com")
            )
        except Exception as e:
            logger.error(f"ID token verification failed: {e}")
            raise ValueError(f"Invalid or expired security token: {e}")

    def sign_out(self) -> None:
        """Sign out active session."""
        logger.info("User signed out from Firebase auth session.")

    def _update_profile(self, id_token: str, display_name: str) -> None:
        """Helper to set user display name in Firebase."""
        url = f"{self.IDENTITY_TOOLKIT_URL}:update?key={self.api_key}"
        payload = {
            "idToken": id_token,
            "displayName": display_name,
            "returnSecureToken": False
        }
        try:
            requests.post(url, json=payload)
        except Exception as e:
            logger.warning(f"Failed to update profile display name: {e}")
