"""Native FastAPI gateway for the modular commerce monolith."""

from __future__ import annotations

import os
import sys
import threading
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import (
    DEFAULT_LOCAL_CORS_ORIGINS,
    cors_origins,
    health_cache_ttl_seconds,
    required_services,
    should_eager_service_load,
    should_strict_startup,
)
from .health import HealthCache, get_cached_health_snapshot, probe_service_health
from .service_loader import LazyApplication, ServiceMount, ROOT, build_mounts

_build_mounts = build_mounts
_probe_service_health = probe_service_health


def create_application() -> FastAPI:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    from shared.security.secrets import validate_secret_provider_connectivity

    validate_secret_provider_connectivity()

    mounts = _build_mounts()
    loaded_apps: dict[str, Any] = {}
    load_errors: dict[str, str] = {}
    eager_service_load = should_eager_service_load()
    load_lock = threading.Lock()

    def ensure_service_loaded(name: str, mount: ServiceMount) -> Any:
        service_app = loaded_apps.get(name)
        if service_app is not None:
            return service_app

        with load_lock:
            service_app = loaded_apps.get(name)
            if service_app is not None:
                return service_app

            try:
                service_app = mount.app_factory()
            except SystemExit as exc:
                error_msg = f"SystemExit: {exc}"
                load_errors[name] = error_msg
                print(f"[monolith_fastapi] failed to load {name} ({error_msg})", file=sys.stderr)
                raise RuntimeError(error_msg) from exc
            except Exception as exc:
                error_msg = str(exc)
                load_errors[name] = error_msg
                print(f"[monolith_fastapi] failed to load {name}: {error_msg}", file=sys.stderr)
                raise

            loaded_apps[name] = service_app
            load_errors.pop(name, None)
            return service_app

    if eager_service_load:
        for name, mount in mounts.items():
            try:
                ensure_service_loaded(name, mount)
            except Exception:
                continue

    missing_required = [service for service in required_services(list(mounts.keys())) if service not in loaded_apps]
    if should_strict_startup() and eager_service_load and missing_required:
        missing_details = ", ".join(
            f"{service}: {load_errors.get(service, 'not loaded')}" for service in missing_required
        )
        raise RuntimeError(
            "FastAPI monolith startup failed. Missing required services -> "
            f"{missing_details}. "
            "Set MONOLITH_STRICT_STARTUP=false to allow degraded startup."
        )

    app = FastAPI(
        title="Naster Monolith Gateway (FastAPI)",
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
    )
    health_cache = HealthCache()
    allow_origins = cors_origins()
    allow_local_origin_regex = allow_origins == DEFAULT_LOCAL_CORS_ORIGINS

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?" if allow_local_origin_regex else None,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Trace-ID", "X-Service-Name"],
    )

    @app.get("/")
    async def index():
        return {
            "service": "naster-monolith-fastapi",
            "status": "running",
            "modules": {
                name: {
                    "mounted": name in loaded_apps,
                    "base_path": mount.mount_path,
                    "health_path": f"{mount.mount_path}{mount.health_path}",
                    "kind": "asgi",
                }
                for name, mount in mounts.items()
            },
        }

    @app.get("/health")
    async def health():
        payload = get_cached_health_snapshot(
            health_cache,
            mounts,
            loaded_apps,
            load_errors,
            health_cache_ttl_seconds(),
            _probe_service_health,
            ensure_service_loaded,
        )
        return JSONResponse(
            status_code=200 if payload["status"] == "healthy" else 503,
            content=payload,
        )

    auth_app = loaded_apps.get("auth")
    if auth_app is not None:
        app.mount("/auth/auth", auth_app, name="auth-legacy")
    elif not eager_service_load:
        app.mount("/auth/auth", LazyApplication(lambda: ensure_service_loaded("auth", mounts["auth"])), name="auth-legacy")

    for name, mount in mounts.items():
        service_app = loaded_apps.get(name)
        if service_app is None and not eager_service_load:
            service_app = LazyApplication(lambda name=name, mount=mount: ensure_service_loaded(name, mount))
        if service_app is None:
            continue
        app.mount(mount.mount_path, service_app, name=name)

    return app


_application_instance: FastAPI | None = None
_application_lock = threading.Lock()


def get_application() -> FastAPI:
    global _application_instance

    application = _application_instance
    if application is not None:
        return application

    with _application_lock:
        if _application_instance is None:
            _application_instance = create_application()
        return _application_instance


if os.getenv("MONOLITH_EAGER_APP_BOOTSTRAP", "true").lower() == "true":
    application = get_application()
else:
    application = LazyApplication(get_application)
