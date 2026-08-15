import os
import firebase_admin
from firebase_admin import credentials
from src.config import settings
from src.logger import get_logger

logger = get_logger("firebase_init")


def initialize_firebase_admin():
    """
    Initialize Firebase Admin SDK singleton.
    Uses FIREBASE_SERVICE_ACCOUNT_KEY path or default GCP Application Credentials on Cloud Run.
    """
    if firebase_admin._apps:
        return firebase_admin.get_app()

    key_path = settings.FIREBASE_SERVICE_ACCOUNT_KEY
    try:
        if key_path and os.path.exists(key_path):
            cred = credentials.Certificate(key_path)
            app = firebase_admin.initialize_app(cred)
            logger.info(f"Firebase Admin initialized using service account key: {key_path}")
            return app
        else:
            # Fallback to GCP Default Credentials (useful when deployed to GCP Cloud Run)
            app = firebase_admin.initialize_app()
            logger.info("Firebase Admin initialized using default GCP credentials.")
            return app
    except Exception as e:
        logger.warning(f"Firebase Admin initialization deferred: {e}")
        return None
