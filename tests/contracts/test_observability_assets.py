"""Contract checks for observability SLO/alert/dashboard assets."""

from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]

SLO_DOC = ROOT_DIR / "docs" / "observability" / "SLOS.md"
PROM_CFG = ROOT_DIR / "infra" / "observability" / "prometheus" / "prometheus.monolith.yml"
ALERT_RULES = ROOT_DIR / "infra" / "observability" / "prometheus" / "alerts" / "monolith-slo-alerts.yml"

DASHBOARDS = [
    ROOT_DIR / "infra" / "observability" / "grafana" / "dashboards" / "auth-service.json",
    ROOT_DIR / "infra" / "observability" / "grafana" / "dashboards" / "catalog-service.json",
    ROOT_DIR / "infra" / "observability" / "grafana" / "dashboards" / "cart-service.json",
    ROOT_DIR / "infra" / "observability" / "grafana" / "dashboards" / "orders-service.json",
    ROOT_DIR / "infra" / "observability" / "grafana" / "dashboards" / "notifications-service.json",
    ROOT_DIR / "infra" / "observability" / "grafana" / "dashboards" / "payments-service.json",
]


def test_observability_core_assets_exist() -> None:
    assert SLO_DOC.exists(), f"Missing SLO doc: {SLO_DOC}"
    assert PROM_CFG.exists(), f"Missing Prometheus config: {PROM_CFG}"
    assert ALERT_RULES.exists(), f"Missing alert rules: {ALERT_RULES}"
    for dashboard in DASHBOARDS:
        assert dashboard.exists(), f"Missing dashboard: {dashboard}"


def test_slo_doc_contains_required_sections() -> None:
    content = SLO_DOC.read_text(encoding="utf-8")
    required_markers = [
        "## SLO Targets",
        "## Core SLIs (PromQL)",
        "## Alert Strategy",
        "## Dashboards",
    ]
    for marker in required_markers:
        assert marker in content, f"Missing section in SLO doc: {marker}"


def test_alert_rules_cover_key_services() -> None:
    content = ALERT_RULES.read_text(encoding="utf-8")
    required_markers = [
        "MonolithServiceDown",
        "MonolithHighHttpErrorRate",
        "MonolithHighHttpLatencyP95",
        "NotificationsHighFailureRatio",
        "PaymentsDeclineRatioHigh",
    ]
    for marker in required_markers:
        assert marker in content, f"Missing alert rule marker: {marker}"
