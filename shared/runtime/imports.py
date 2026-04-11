"""Helpers to isolate service-local imports from global interpreter state."""

from __future__ import annotations

import sys
from contextlib import contextmanager
from pathlib import Path
from types import ModuleType
from typing import Any, Iterator


_MISSING = object()


def _module_origin(module: Any) -> Path | None:
    if module is None:
        return None

    module_file = getattr(module, "__file__", None)
    if module_file:
        try:
            return Path(module_file).resolve()
        except OSError:
            return None

    module_paths = getattr(module, "__path__", None)
    if module_paths:
        for module_path in module_paths:
            try:
                return Path(module_path).resolve()
            except OSError:
                continue
    return None


def _is_within(path: Path | None, root: Path) -> bool:
    if path is None:
        return False
    try:
        path.relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _matches_any_service_root(module: Any, service_roots: tuple[Path, ...]) -> bool:
    origin = _module_origin(module)
    return any(_is_within(origin, root) for root in service_roots)


def load_module_from_file(
    module_name: str,
    file_path: Path,
    *,
    reuse_existing: bool = True,
) -> ModuleType:
    """Carga un modulo Python desde un path absoluto de archivo."""

    resolved_file_path = file_path.resolve()
    existing = sys.modules.get(module_name)
    if reuse_existing and isinstance(existing, ModuleType):
        existing_origin = _module_origin(existing)
        if existing_origin == resolved_file_path:
            return existing

    if existing is not None:
        sys.modules.pop(module_name, None)

    spec = __import__("importlib.util").util.spec_from_file_location(module_name, str(resolved_file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module from {file_path}")

    module = __import__("importlib.util").util.module_from_spec(spec)
    try:
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        return module
    except Exception:
        sys.modules.pop(module_name, None)
        if existing is not None:
            sys.modules[module_name] = existing
        raise


@contextmanager
def isolated_service_imports(
    *,
    service_roots: tuple[Path, ...],
    extra_sys_paths: tuple[Path, ...] = (),
    preserve_modules: set[str] | None = None,
) -> Iterator[None]:
    original_sys_path = list(sys.path)
    module_snapshot: dict[str, ModuleType | None] = {
        name: sys.modules.get(name) for name in tuple(sys.modules.keys())
    }
    preserved = set(preserve_modules or set())

    try:
        for path in reversed(extra_sys_paths):
            path_str = str(path)
            if path_str in sys.path:
                sys.path.remove(path_str)
            sys.path.insert(0, path_str)

        for module_name, module in tuple(sys.modules.items()):
            if module_name in preserved:
                continue
            if _matches_any_service_root(module, service_roots):
                sys.modules.pop(module_name, None)

        yield
    finally:
        sys.path[:] = original_sys_path

        for module_name in set(sys.modules).union(module_snapshot):
            if module_name in preserved:
                continue

            current_module = sys.modules.get(module_name)
            original_module = module_snapshot.get(module_name, _MISSING)
            if not _matches_any_service_root(current_module, service_roots) and not _matches_any_service_root(
                original_module,
                service_roots,
            ):
                continue

            if original_module is _MISSING:
                sys.modules.pop(module_name, None)
            elif current_module is not original_module:
                if original_module is None:
                    sys.modules.pop(module_name, None)
                else:
                    assert isinstance(original_module, ModuleType)
                    sys.modules[module_name] = original_module
