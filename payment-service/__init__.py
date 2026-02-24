"""
Payment Service Application
"""

try:
    from .app.app import app, create_app
except Exception:  # pragma: no cover - import fallback for test collection mode
    from app.app import app, create_app

__version__ = "1.0.0"
__all__ = ["app", "create_app"]
