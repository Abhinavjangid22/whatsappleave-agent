import logging
import os
from typing import Dict, Optional

from dotenv import load_dotenv


def load_environment() -> None:
    load_dotenv()


def configure_logging() -> None:
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def validate_twilio_payload(payload: Dict[str, str]) -> Optional[str]:
    if not payload.get("Body", "").strip():
        return "Body is required."
    if not payload.get("From", "").strip():
        return "From is required."
    return None
