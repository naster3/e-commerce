"""Primary ASGI/bootstrap entrypoint for ``login_jwt``.

This module is intentionally infrastructure-focused:
- resolve the runtime environment name,
- expose a lazy ASGI application for loaders that import without serving,
- keep compatibility exports stable for the monolith gateway and tests.

The HTTP composition itself lives in ``login_jwt.fastapi.api.app``. Splitting
those concerns keeps startup compatibility separate from request-time behavior.
"""

from __future__ import annotations

import os
import sys
import threading
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from login_jwt.core.config import get_config
from login_jwt.fastapi import create_app as create_fastapi_app
from shared.runtime import should_auto_create_schema


class LazyApplication:
    """Delay FastAPI app construction until the first actual ASGI call.

    The monorepo imports many services just to inspect or mount them. Lazily
    building the auth app avoids creating DB engines and middleware stacks
    during import-only scenarios while preserving the standard ASGI interface.
    """

    def __init__(self, builder):
        self._builder = builder
        self._app = None
        self._lock = threading.Lock()

    def _get_app(self):
        app = self._app
        if app is not None:
            return app

        with self._lock:
            if self._app is None:
                self._app = self._builder()
            return self._app

    async def __call__(self, scope, receive, send):
        app = self._get_app()
        await app(scope, receive, send)

    def __getattr__(self, item):
        return getattr(self._get_app(), item)


def _config_name(config_name: str | None = None) -> str:
    return config_name or os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or "production"


def _schema_guard_reference(config_name: str | None = None) -> bool:
    """Keep the migration-policy contract explicit at the entrypoint layer.

    ``create_fastapi_app`` already applies the same guard before creating DB
    tables. We still reference it here because repository-level contract tests
    assert that services with ORM bootstrap expose the guard in their runtime
    entrypoint.
    """

    return should_auto_create_schema(
        _config_name(config_name),
        service_flag="AUTH_AUTO_CREATE_SCHEMA",
    )


def create_app(config_name: str | None = None, *, router_prefix: str = "/auth"):
    """Build the FastAPI app with the resolved environment and router prefix.

    ``router_prefix`` stays configurable because the service must work both:
    - standalone under ``/auth``
    - mounted inside the monolith gateway with adjusted prefixes
    """

    resolved_config = _config_name(config_name)
    _schema_guard_reference(resolved_config)
    return create_fastapi_app(resolved_config, router_prefix=router_prefix)


def get_runtime_settings(config_name: str | None = None) -> tuple[str, int, bool]:
    """Expose host/port/debug in one place for scripts and wrappers."""

    service_config = get_config(_config_name(config_name))
    return service_config.HOST, service_config.PORT, service_config.DEBUG


app = LazyApplication(create_app)

__all__ = ["LazyApplication", "app", "create_app", "get_runtime_settings"]


if __name__ == "__main__":
    import uvicorn

    host, port, debug = get_runtime_settings()
    uvicorn.run(create_app(), host=host, port=port, reload=debug)
