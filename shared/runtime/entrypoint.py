"""Helpers compartidos para arrancar servicios ASGI con Uvicorn."""

from __future__ import annotations

from pathlib import Path


def run_uvicorn_factory_app(
    app_path: str,
    *,
    host: str,
    port: int,
    reload: bool,
    app_dir: str | Path | None = None,
) -> None:
    """Ejecuta una app factory con el contrato uniforme del monorepo.

    Todos los servicios standalone usan el mismo patrón:
    - import string en lugar de una instancia precargada,
    - ``factory=True`` para que el reloader reconstruya la app,
    - y ``app_dir`` solo cuando el servicio lo necesita para resolver imports.
    """

    import uvicorn

    run_kwargs = {
        "host": host,
        "port": port,
        "reload": reload,
        "factory": True,
    }
    if app_dir is not None:
        run_kwargs["app_dir"] = str(app_dir)

    uvicorn.run(app_path, **run_kwargs)
