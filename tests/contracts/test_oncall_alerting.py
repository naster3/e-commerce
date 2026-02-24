"""Contract checks for on-call alerting policy and observability routing."""

from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
ONCALL_DOC = ROOT_DIR / "docs" / "operations" / "ONCALL_ALERTING.md"
ALERTMANAGER_CFG = ROOT_DIR / "infra" / "observability" / "alertmanager" / "alertmanager.yml"


def test_oncall_alerting_docs_and_configs_exist() -> None:
    assert ONCALL_DOC.exists(), f"Missing on-call doc: {ONCALL_DOC}"
    assert ALERTMANAGER_CFG.exists(), f"Missing alertmanager config: {ALERTMANAGER_CFG}"


def test_oncall_doc_contains_required_sections() -> None:
    content = ONCALL_DOC.read_text(encoding="utf-8")
    required = [
        "## Service Ownership",
        "## Alert Severity Policy",
        "## Escalation Timeline",
        "## Verification Checklist",
    ]
    for marker in required:
        assert marker in content, f"Missing section in {ONCALL_DOC}: {marker}"


def test_alertmanager_routes_all_services() -> None:
    content = ALERTMANAGER_CFG.read_text(encoding="utf-8")
    for service in [
        "auth-service",
        "catalog-service",
        "cart-service",
        "orders-service",
        "notifications-service",
        "payments-service",
    ]:
        assert f'service="{service}"' in content, f"Missing route for service={service}"
