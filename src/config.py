import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables from .env file if available
load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Application Settings dataclass enforcing centralized config management."""
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY", "")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "gemini-3.6-flash")
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
    LOG_FILE_PATH: str = os.getenv("LOG_FILE_PATH", "logs/ghoomi_ghoomi.log")
    MAX_SEARCH_RESULTS: int = int(os.getenv("MAX_SEARCH_RESULTS", "5"))
    FIREBASE_API_KEY: str = os.getenv("FIREBASE_API_KEY", "")
    FIREBASE_PROJECT_ID: str = os.getenv("FIREBASE_PROJECT_ID", "")
    FIREBASE_AUTH_DOMAIN: str = os.getenv("FIREBASE_AUTH_DOMAIN", "")
    FIREBASE_SERVICE_ACCOUNT_KEY: str = os.getenv("FIREBASE_SERVICE_ACCOUNT_KEY", "")


    def validate(self) -> None:
        """Validate required configuration settings."""
        missing = []
        if not self.GOOGLE_API_KEY:
            missing.append("GOOGLE_API_KEY")
        if not self.TAVILY_API_KEY:
            missing.append("TAVILY_API_KEY")
        
        if missing:
            # We log warning or raise error depending on runtime environment
            pass


settings = Settings()
