"""Contract checks for security operations documentation."""

from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
RUNBOOK_PATH = ROOT_DIR / "docs" / "security" / "SECRET_ROTATION_RUNBOOK.md"


def test_secret_rotation_runbook_exists() -> None:
    assert RUNBOOK_PATH.exists(), f"Missing runbook: {RUNBOOK_PATH}"


def test_secret_rotation_runbook_contains_required_sections() -> None:
    content = RUNBOOK_PATH.read_text(encoding="utf-8")
    required_markers = [
        "## Rotation Calendar",
        "## Procedure A: JWT Key Rotation (kid-based, no downtime)",
        "SECRETS_PROVIDER=vault",
        "SECRETS_PROVIDER=aws-secrets-manager",
        "SECRETS_PROVIDER=gcp-secret-manager",
        "## Rollback Plan (Operational)",
        "## Evidence and Audit Artifacts",
    ]
    for marker in required_markers:
        assert marker in content, f"Missing required section in runbook: {marker}"
