"""Reusable runtime lifecycle management for ASGI apps."""

from __future__ import annotations

import atexit
import logging
from typing import Any, Callable


def _ensure_state_namespace(app) -> Any:
    """Return an app.state-like namespace and create it if missing."""
    state = getattr(app, "state", None)
    if state is None:
        class _State:
            pass
        state = _State()
        setattr(app, "state", state)
    return state


class RuntimeLifecycle:
    """Manage worker bootstrap/shutdown with one shared pattern."""

    def __init__(
        self,
        *,
        extension_key: str,
        bootstrap: Callable[[], Any],
        shutdown: Callable[[Any], None],
        logger: logging.Logger | None = None,
    ) -> None:
        self.extension_key = extension_key
        self._bootstrap = bootstrap
        self._shutdown = shutdown
        self._logger = logger or logging.getLogger(__name__)
        self._state: Any = None
        self._shutdown_registered = False

    def start(self, app) -> Any:
        """Bootstrap runtime state and attach it to app.state."""
        if self._state is not None:
            self.stop()

        self._state = self._bootstrap()
        state = _ensure_state_namespace(app)
        setattr(state, self.extension_key, self._state)

        if not self._shutdown_registered:
            atexit.register(self.stop)
            self._shutdown_registered = True
        return self._state

    def stop(self) -> None:
        """Shutdown runtime state if initialized."""
        if self._state is None:
            return
        try:
            self._shutdown(self._state)
        except Exception as exc:  # pragma: no cover - defensive
            self._logger.debug("Runtime shutdown warning: %s", exc, exc_info=True)
        finally:
            self._state = None
