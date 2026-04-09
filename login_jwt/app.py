"""Compatibility entrypoint for ``login_jwt``.

The real bootstrap logic lives in ``login_jwt.bootstrap.entrypoint``. This
module stays in place because external callers, tests and the monolith gateway
still import ``login_jwt.app`` directly.
"""

from __future__ import annotations

from login_jwt.bootstrap.entrypoint import LazyApplication, app, create_app, get_runtime_settings

__all__ = ["LazyApplication", "app", "create_app", "get_runtime_settings"]


if __name__ == "__main__":
    import uvicorn

    host, port, debug = get_runtime_settings()
    uvicorn.run(
        "login_jwt.app:create_app",
        host=host,
        port=port,
        reload=debug,
        factory=True,
    )
