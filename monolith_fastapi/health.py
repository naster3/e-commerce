"""Health snapshot helpers for the monolith FastAPI gateway."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class HealthCache:
    payload: dict[str, Any] | None = None
    expires_at: float = 0.0
    lock: threading.Lock | None = None

    def __post_init__(self) -> None:
        if self.lock is None:
            self.lock = threading.Lock()


def probe_service_health(service_app: Any, mount: Any) -> tuple[bool, int | None, str | None]:
    from fastapi.testclient import TestClient

    with TestClient(service_app) as client:
        response = client.get(mount.health_path)
    return 200 <= response.status_code < 300, response.status_code, None


def build_health_snapshot(
    mounts: dict[str, Any],
    loaded_apps: dict[str, Any],
    load_errors: dict[str, str],
    probe_health: Callable[[Any, Any], tuple[bool, int | None, str | None]],
    load_service: Callable[[str, Any], Any] | None = None,
) -> dict[str, Any]:
    overall_ok = True
    services: dict[str, dict[str, Any]] = {}

    for name, mount in mounts.items():
        service_app = loaded_apps.get(name)
        if service_app is None:
            if load_service is not None:
                try:
                    service_app = load_service(name, mount)
                except Exception as exc:
                    overall_ok = False
                    services[name] = {
                        "status": "down",
                        "error": load_errors.get(name, str(exc)),
                        "kind": "asgi",
                    }
                    continue
            else:
                overall_ok = False
                services[name] = {
                    "status": "down",
                    "error": load_errors.get(name, "failed to load"),
                    "kind": "asgi",
                }
                continue

        try:
            ok, status_code, _ = probe_health(service_app, mount)
            overall_ok = overall_ok and ok
            services[name] = {
                "status": "up" if ok else "degraded",
                "status_code": status_code,
                "kind": "asgi",
            }
        except Exception as exc:
            overall_ok = False
            services[name] = {"status": "down", "error": str(exc), "kind": "asgi"}

    return {
        "status": "healthy" if overall_ok else "degraded",
        "services": services,
        "checked_at": time.time(),
    }


def get_cached_health_snapshot(
    cache: HealthCache,
    mounts: dict[str, Any],
    loaded_apps: dict[str, Any],
    load_errors: dict[str, str],
    ttl_seconds: float,
    probe_health: Callable[[Any, Any], tuple[bool, int | None, str | None]],
    load_service: Callable[[str, Any], Any] | None = None,
) -> dict[str, Any]:
    now = time.monotonic()
    if cache.payload is not None and now < cache.expires_at:
        return cache.payload

    assert cache.lock is not None
    with cache.lock:
        now = time.monotonic()
        if cache.payload is not None and now < cache.expires_at:
            return cache.payload

        payload = build_health_snapshot(
            mounts,
            loaded_apps,
            load_errors,
            probe_health,
            load_service,
        )
        cache.payload = payload
        cache.expires_at = now + max(0.0, ttl_seconds)
        return payload
