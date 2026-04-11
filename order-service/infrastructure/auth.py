"""Order service auth utilities backed by shared auth core."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType
from typing import Any, Dict, Optional

from config import get_config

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

from shared.security.core import AuthConfig, SharedAuth


_config = get_config()
_auth_config = AuthConfig.from_env(
    environment=os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "development"))
)
if not _auth_config.jwt_secret_key:
    _auth_config.jwt_secret_key = _config.JWT_SECRET
if not _auth_config.api_key:
    _auth_config.api_key = _config.API_KEY
if _config.JWT_ALGORITHM:
    _auth_config.jwt_algorithm = _config.JWT_ALGORITHM

_auth = SharedAuth(
    _auth_config,
    logger_name=__name__,
)


def generate_jwt(
    user_id: str, additional_claims: Optional[Dict[str, Any]] = None
) -> str:
    """Generate a JWT token for tests/internal tooling."""
    return _auth.generate_jwt(user_id, additional_claims)
