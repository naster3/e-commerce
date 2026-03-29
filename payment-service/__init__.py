"""Payment Service Application."""

from __future__ import annotations

import sys
from pathlib import Path

SERVICE_ROOT = Path(__file__).resolve().parent
ROOT_DIR = SERVICE_ROOT.parent

def _prioritize_path(path: Path) -> None:
    path_str = str(path)
    if path_str in sys.path:
        sys.path.remove(path_str)
    sys.path.insert(0, path_str)


_prioritize_path(ROOT_DIR)
_prioritize_path(SERVICE_ROOT)

existing_app = sys.modules.get("app")
if existing_app is not None:
    app_file = getattr(existing_app, "__file__", "") or ""
    app_path = getattr(existing_app, "__path__", None)
    if app_path is None and str(SERVICE_ROOT) not in app_file:
        sys.modules.pop("app", None)

try:
    from .app.app import app, create_app
except Exception:  # pragma: no cover - import fallback for direct path imports
    from app.app import app, create_app

__version__ = "1.0.0"
__all__ = ["app", "create_app"]
