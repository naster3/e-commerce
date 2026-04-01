"""Public entrypoints for the auth service package.

This subpackage groups all compatibility-facing modules in one place:
- ASGI/bootstrap entrypoint
- legacy config alias
- legacy ``fastapi_app`` alias

Keeping them together makes the root package smaller while still preserving
stable import paths for the rest of the monorepo.
"""

from .app import app, create_app, get_runtime_settings

__all__ = ["app", "create_app", "get_runtime_settings"]

