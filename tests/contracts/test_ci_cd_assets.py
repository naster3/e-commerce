"""Contract checks for CI/CD quality gates and workflow assets."""

from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
CI_WORKFLOW = ROOT_DIR / ".github" / "workflows" / "ci.yml"
OPS_WORKFLOW = ROOT_DIR / ".github" / "workflows" / "ops-scheduled.yml"
DOC_PATH = ROOT_DIR / "docs" / "operations" / "CICD_QUALITY_GATES.md"


def test_ci_cd_workflows_exist() -> None:
    assert CI_WORKFLOW.exists(), f"Missing workflow: {CI_WORKFLOW}"
    assert OPS_WORKFLOW.exists(), f"Missing workflow: {OPS_WORKFLOW}"
    assert DOC_PATH.exists(), f"Missing CI/CD doc: {DOC_PATH}"


def test_ci_workflow_contains_required_jobs() -> None:
    content = CI_WORKFLOW.read_text(encoding="utf-8")
    required = [
        "backend-contracts:",
        "web-quality:",
        "security-scans:",
        "pytest tests/contracts -q",
        "pnpm --dir ./web quality:prod",
        "pnpm --dir ./web test:e2e",
        "pip-audit -r requirements.txt",
    ]
    for marker in required:
        assert marker in content, f"Missing marker in {CI_WORKFLOW}: {marker}"


def test_ops_workflow_contains_synthetic_and_contract_jobs() -> None:
    content = OPS_WORKFLOW.read_text(encoding="utf-8")
    required = [
        "synthetic-web-monitor:",
        "contracts-and-runbooks:",
        "pnpm --dir ./web perf:synthetic",
        "tests/contracts/test_security_runbook.py",
    ]
    for marker in required:
        assert marker in content, f"Missing marker in {OPS_WORKFLOW}: {marker}"

