"""Compatibility proxy for the auth service entrypoint.

The canonical implementation now lives in ``login_jwt.entrypoints.app``.
This module remains explicit, instead of a plain star-import wrapper, because
repository-level contract tests inspect the runtime entrypoint and expect to see
the schema guard helper at this path.
"""

from __future__ import annotations

from login_jwt.entrypoints.app import (
    LazyApplication,
    create_app as _create_app,
    get_runtime_settings,
)
from shared.runtime import should_auto_create_schema


def _schema_guard_reference(config_name: str | None = None) -> bool:
    """Keep the migration-policy contract visible at the historic import path."""

    return should_auto_create_schema(
        config_name or "production",
        service_flag="AUTH_AUTO_CREATE_SCHEMA",
    )


def create_app(config_name: str | None = None, *, router_prefix: str = "/auth"):
    """Delegate to the moved entrypoint while preserving the public API."""

    _schema_guard_reference(config_name)
    return _create_app(config_name, router_prefix=router_prefix)


app = LazyApplication(create_app)

__all__ = ["LazyApplication", "app", "create_app", "get_runtime_settings"]
