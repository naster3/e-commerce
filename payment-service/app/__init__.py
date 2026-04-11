"""Payment service package.

Este paquete se importa como `app.*` desde la carpeta del servicio. Para que
los modulos internos puedan usar `shared.*` sin mutar `sys.path`, registramos
el paquete real del repositorio una sola vez al cargar `app`.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType


ROOT_DIR = Path(__file__).resolve().parents[2]
SHARED_INIT = ROOT_DIR / "shared" / "__init__.py"


def _ensure_shared_package() -> None:
    """Carga el paquete compartido del monorepo si aun no existe."""
    existing = sys.modules.get("shared")
    if isinstance(existing, ModuleType):
        return

    spec = importlib.util.spec_from_file_location(
        "shared",
        str(SHARED_INIT),
        submodule_search_locations=[str(SHARED_INIT.parent)],
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load shared package from {SHARED_INIT}")

    module = importlib.util.module_from_spec(spec)
    sys.modules["shared"] = module
    spec.loader.exec_module(module)


_ensure_shared_package()

