"""Payment Service Application."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import threading

SERVICE_ROOT = Path(__file__).resolve().parent


class LazyApplication:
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


def _load_fastapi_module():
    module_name = "payment_service_fastapi_app_module"
    existing = globals().get(module_name)
    if existing is not None:
        return existing

    spec = importlib.util.spec_from_file_location(module_name, SERVICE_ROOT / "fastapi_app.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load payment FastAPI app module")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    globals()[module_name] = module
    return module


def create_app():
    module = _load_fastapi_module()
    return module.create_app()


app = LazyApplication(create_app)

__version__ = "1.0.0"
__all__ = ["app", "create_app"]
