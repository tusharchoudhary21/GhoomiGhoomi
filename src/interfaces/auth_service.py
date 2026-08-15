from abc import ABC, abstractmethod
from typing import Optional
from src.domain.user import User


class IAuthService(ABC):
    """Abstract interface (Port) for Authentication Services."""

    @abstractmethod
    def sign_up(self, email: str, password: str, display_name: Optional[str] = None) -> User:
        """
        Create a new user account with email and password.

        :param email: User email
        :param password: Password string
        :param display_name: Optional user display name
        :return: Authenticated User domain model
        """
        pass

    @abstractmethod
    def sign_in(self, email: str, password: str) -> User:
        """
        Authenticate user with email and password credentials.

        :param email: Registered email
        :param password: Password string
        :return: Authenticated User domain model
        """
        pass

    @abstractmethod
    def verify_id_token(self, id_token: str) -> User:
        """
        Verify a Firebase ID token (e.g. from Google Sign-In OAuth popup).

        :param id_token: JWT ID token string
        :return: Verified User domain model
        """
        pass

    @abstractmethod
    def sign_out(self) -> None:
        """Sign out the active session."""
        pass
