"""Configuration for the Sanity catalog service."""

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

from dotenv import load_dotenv

SERVICE_ROOT = Path(__file__).resolve().parents[1]
ROOT_DIR = Path(__file__).resolve().parents[2]


def _ensure_shared_package() -> None:
    existing = sys.modules.get("shared")
    if isinstance(existing, ModuleType):
        return

    shared_init = ROOT_DIR / "shared" / "__init__.py"
    spec = importlib.util.spec_from_file_location(
        "shared",
        str(shared_init),
        submodule_search_locations=[str(shared_init.parent)],
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load shared package from {shared_init}")

    module = importlib.util.module_from_spec(spec)
    sys.modules["shared"] = module
    spec.loader.exec_module(module)


_ensure_shared_package()

from shared.security.secrets import get_secret, get_secret_strict

load_dotenv(SERVICE_ROOT / ".env")
load_dotenv()

DEFAULT_CORS_ORIGINS = ",".join(
    [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
)


class Config:
    # Runtime
    SECRET_KEY = get_secret_strict(
        "SECRET_KEY",
        default_dev="dev-secret-key-change-in-production",
        environment=os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "development")),
    )
    DEBUG = os.getenv("APP_DEBUG", os.getenv("DEBUG", "False")).lower() == "true"
    DEBUG_QUERY_ENABLED = os.getenv("SANITY_DEBUG_QUERY_ENABLED", "False").lower() == "true"
    HOST = os.getenv("APP_HOST", os.getenv("HOST", "127.0.0.1"))
    PORT = int(os.getenv("APP_PORT", os.getenv("PORT", 5001)))

    # Sanity
    SANITY_PROJECT_ID = os.getenv("SANITY_PROJECT_ID")
    SANITY_DATASET = os.getenv("SANITY_DATASET", "production")
    SANITY_TOKEN = get_secret("SANITY_TOKEN", default="")
    SANITY_API_VERSION = os.getenv("SANITY_API_VERSION", "2023-05-03")
    SANITY_USE_CDN = os.getenv("SANITY_USE_CDN", "True").lower() == "true"

    # CORS
    CORS_ORIGINS = [
        item.strip()
        for item in os.getenv("CORS_ORIGINS", DEFAULT_CORS_ORIGINS).split(",")
        if item.strip()
    ]

    @staticmethod
    def validate():
        """Validate required runtime configuration."""
        if not Config.SANITY_PROJECT_ID:
            raise ValueError("SANITY_PROJECT_ID no esta configurado")
        if not Config.SANITY_TOKEN:
            raise ValueError("SANITY_TOKEN no esta configurado")
