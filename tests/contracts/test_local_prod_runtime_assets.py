"""Contract checks for local production-like runtime assets."""

from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
LOCAL_PROD_COMPOSE = ROOT_DIR / "docker" / "compose" / "local-prod.yml"


def test_local_prod_compose_exists() -> None:
    assert LOCAL_PROD_COMPOSE.exists(), f"Missing local runtime compose file: {LOCAL_PROD_COMPOSE}"


def test_local_prod_monolith_healthcheck_uses_gateway_health_endpoint() -> None:
    content = LOCAL_PROD_COMPOSE.read_text(encoding="utf-8")
    assert 'http://localhost:5000/health' in content, (
        "The monolith container must use /health for readiness checks."
    )
    assert 'http://localhost:5000/' not in content.replace('http://localhost:5000/health', ''), (
        "The monolith container readiness check must not target /."
    )
