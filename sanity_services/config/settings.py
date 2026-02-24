"""Configuration for the Sanity catalog service."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

SERVICE_ROOT = Path(__file__).resolve().parents[1]
ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security.secrets import get_secret, get_secret_strict

load_dotenv(SERVICE_ROOT / ".env")
load_dotenv()


class Config:
    # Flask
    SECRET_KEY = get_secret_strict(
        "SECRET_KEY",
        default_dev="dev-secret-key-change-in-production",
        environment=os.getenv("FLASK_ENV", "development"),
    )
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 5001))

    # Sanity
    SANITY_PROJECT_ID = os.getenv("SANITY_PROJECT_ID")
    SANITY_DATASET = os.getenv("SANITY_DATASET", "production")
    SANITY_TOKEN = get_secret("SANITY_TOKEN", default="")
    SANITY_API_VERSION = os.getenv("SANITY_API_VERSION", "2023-05-03")
    SANITY_USE_CDN = os.getenv("SANITY_USE_CDN", "True").lower() == "true"

    # CORS
    CORS_ORIGINS = [
        item.strip()
        for item in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
        if item.strip()
    ]

    @staticmethod
    def validate():
        """Validate required runtime configuration."""
        if not Config.SANITY_PROJECT_ID:
            raise ValueError("SANITY_PROJECT_ID no esta configurado")
        if not Config.SANITY_TOKEN:
            raise ValueError("SANITY_TOKEN no esta configurado")
