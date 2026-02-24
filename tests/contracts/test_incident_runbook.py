"""Contract checks for operational incident runbook."""

from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
RUNBOOK_PATH = ROOT_DIR / "docs" / "operations" / "INCIDENT_RESPONSE_RUNBOOK.md"


def test_incident_runbook_exists() -> None:
    assert RUNBOOK_PATH.exists(), f"Missing incident runbook: {RUNBOOK_PATH}"


def test_incident_runbook_contains_required_sections() -> None:
    content = RUNBOOK_PATH.read_text(encoding="utf-8")
    required_markers = [
        "## Severity Levels",
        "## Playbook A: Payment Incident",
        "## Playbook B: Queue / Notification Incident",
        "## Playbook C: Database Incident",
        "## Rollback Triggers",
        "## Recovery Validation",
        "## Postmortem (within 48h)",
    ]
    for marker in required_markers:
        assert marker in content, f"Missing required section in incident runbook: {marker}"
