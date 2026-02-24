"""Authentication routes package."""

from flask import Blueprint

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

# Import modules to register handlers on auth_bp.
from . import profile  # noqa: E402,F401
from . import register_login  # noqa: E402,F401
from . import token  # noqa: E402,F401

__all__ = ["auth_bp"]

