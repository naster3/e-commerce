"""Payment Service Application."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

from shared.http import LazyApplication

SERVICE_ROOT = Path(__file__).resolve().parent


def _load_fastapi_module():
    module_name = "payment_service_entrypoint_module"
    existing = globals().get(module_name)
    if existing is not None:
        return existing

    spec = importlib.util.spec_from_file_location(module_name, SERVICE_ROOT / "entrypoint.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load payment service entrypoint module")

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
