"""Contract checks for observability IaC stack assets."""

from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
COMPOSE_FILE = ROOT_DIR / "infra" / "observability" / "docker-compose.yml"
ALERTMANAGER_FILE = ROOT_DIR / "infra" / "observability" / "alertmanager" / "alertmanager.yml"
GF_DS_FILE = (
    ROOT_DIR
    / "infra"
    / "observability"
    / "grafana"
    / "provisioning"
    / "datasources"
    / "prometheus.yml"
)
GF_DASH_FILE = (
    ROOT_DIR
    / "infra"
    / "observability"
    / "grafana"
    / "provisioning"
    / "dashboards"
    / "dashboards.yml"
)


def test_observability_iac_files_exist() -> None:
    for path in [COMPOSE_FILE, ALERTMANAGER_FILE, GF_DS_FILE, GF_DASH_FILE]:
        assert path.exists(), f"Missing observability IaC asset: {path}"


def test_observability_stack_contains_core_components() -> None:
    content = COMPOSE_FILE.read_text(encoding="utf-8")
    for marker in ["prometheus:", "alertmanager:", "grafana:"]:
        assert marker in content, f"Missing stack service in {COMPOSE_FILE}: {marker}"


def test_alertmanager_contains_escalation_receivers() -> None:
    content = ALERTMANAGER_FILE.read_text(encoding="utf-8")
    for marker in ["pagerduty-critical", "default-email", "severity=\"critical\""]:
        assert marker in content, f"Missing marker in {ALERTMANAGER_FILE}: {marker}"

