"""HTTP helpers for the FastAPI auth service."""

from __future__ import annotations


LOCAL_WEB_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]


def route_path(router_prefix: str, path: str) -> str:
    if not router_prefix:
        return path
    if router_prefix.endswith("/") and path.startswith("/"):
        return f"{router_prefix[:-1]}{path}"
    return f"{router_prefix}{path}"
