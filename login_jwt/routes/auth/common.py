"""Shared helpers and schemas for auth route modules."""

from datetime import datetime, timezone
import sys
from pathlib import Path
from typing import Any

from flask_jwt_extended import get_jwt_identity

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from domain.schemas import UserLoginSchema, UserRegistrationSchema, UserSchema
from shared.http import get_json_dict_or_empty

user_registration_schema = UserRegistrationSchema()
user_login_schema = UserLoginSchema()
user_schema = UserSchema()


def get_current_user_id() -> int:
    """Get current user ID from JWT and normalize to int."""
    user_id = get_jwt_identity()
    if isinstance(user_id, str):
        return int(user_id)
    return int(user_id)


def get_request_json_dict() -> dict[str, Any]:
    """Return JSON body as dict; fallback to empty dict when invalid/missing."""
    return get_json_dict_or_empty()


def token_exp_to_datetime(payload: dict[str, Any] | None) -> datetime:
    """Safely read `exp` claim from a decoded JWT payload."""
    if not isinstance(payload, dict):
        raise ValueError("Invalid token payload")

    exp_value = payload.get("exp")
    if exp_value is None:
        raise ValueError("Token payload does not contain exp claim")

    return datetime.fromtimestamp(int(exp_value), tz=timezone.utc)
