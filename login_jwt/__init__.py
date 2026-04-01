"""Authentication service package.

Public imports are intentionally small and stable. Internal code should prefer
the explicit subpackages:
- ``login_jwt.entrypoints`` for startup/compatibility concerns
- ``login_jwt.fastapi`` for auth HTTP/infrastructure code
"""

from .app import app, create_app, get_runtime_settings

__all__ = ["app", "create_app", "get_runtime_settings"]
