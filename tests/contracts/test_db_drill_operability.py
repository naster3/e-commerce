"""Contract checks for database drill operability assets."""

from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
RUNBOOK = ROOT_DIR / "docs" / "db" / "DRILL_RUNBOOK.md"
EVIDENCE_TEMPLATE = ROOT_DIR / "docs" / "db" / "DRILL_EVIDENCE_TEMPLATE.md"
DRILL_SCRIPT = ROOT_DIR / "scripts" / "db" / "run_restore_drill.ps1"


def test_db_drill_assets_exist() -> None:
    assert RUNBOOK.exists(), f"Missing runbook: {RUNBOOK}"
    assert EVIDENCE_TEMPLATE.exists(), f"Missing evidence template: {EVIDENCE_TEMPLATE}"
    assert DRILL_SCRIPT.exists(), f"Missing drill script: {DRILL_SCRIPT}"


def test_db_drill_runbook_contains_rto_rpo_and_steps() -> None:
    content = RUNBOOK.read_text(encoding="utf-8")
    required = [
        "RTO target",
        "RPO target",
        "## Drill Procedure",
        "## Rollback Criteria",
        "## Post-Drill Actions",
    ]
    for marker in required:
        assert marker in content, f"Missing marker in {RUNBOOK}: {marker}"

