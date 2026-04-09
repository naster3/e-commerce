"""Helpers para retrasar la construccion de apps ASGI."""

from __future__ import annotations

import threading
from typing import Any, Callable


class LazyApplication:
    """Retrasa la construccion de la app hasta la primera llamada ASGI."""

    def __init__(self, builder: Callable[[], Any]) -> None:
        self._builder = builder
        self._app: Any | None = None
        self._lock = threading.Lock()

    def _get_app(self) -> Any:
        app = self._app
        if app is not None:
            return app

        with self._lock:
            if self._app is None:
                self._app = self._builder()
            app = self._app
            assert app is not None
            return app

    async def __call__(self, scope, receive, send) -> None:
        app = self._get_app()
        await app(scope, receive, send)

    def __getattr__(self, item: str) -> Any:
        return getattr(self._get_app(), item)
