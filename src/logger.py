import logging
import os
import sys

try:
    from pythonjsonlogger import jsonlogger
    JSON_LOGGER_AVAILABLE = True
except ImportError:
    jsonlogger = None
    JSON_LOGGER_AVAILABLE = False

from src.config import settings



def get_logger(name: str = "ghoomi_ghoomi") -> logging.Logger:
    """
    Configures and returns a structured JSON logger for ELK integration.
    """
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers if logger is already configured
    if logger.handlers:
        return logger

    log_level = getattr(logging, settings.LOG_LEVEL, logging.INFO)
    logger.setLevel(log_level)

    # Formatter for logging
    if JSON_LOGGER_AVAILABLE:
        formatter = jsonlogger.JsonFormatter(
            "%(timestamp)s %(name)s %(levelname)s %(module)s %(funcName)s %(message)s",
            timestamp=True,
        )
    else:
        formatter = logging.Formatter("[%(asctime)s] %(levelname)s [%(name)s]: %(message)s")


    # Console Handler (stdout)
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    # File Handler (logs/ghoomi_ghoomi.log)
    log_dir = os.path.dirname(settings.LOG_FILE_PATH)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    try:
        file_handler = logging.FileHandler(settings.LOG_FILE_PATH, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        sys.stderr.write(f"Failed to setup file handler for logging: {e}\n")

    return logger
