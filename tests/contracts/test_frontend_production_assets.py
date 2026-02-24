"""Contract checks for frontend production quality assets."""

from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
DOC_PATH = ROOT_DIR / "docs" / "performance" / "FRONTEND_WEB_PERFORMANCE.md"
PLAYWRIGHT_CONFIG = ROOT_DIR / "web" / "playwright.config.ts"
CRITICAL_FLOWS_SPEC = ROOT_DIR / "web" / "tests" / "e2e" / "critical-flows.spec.ts"
PERF_BUDGET = ROOT_DIR / "web" / "perf-budget.json"
BUNDLE_SCRIPT = ROOT_DIR / "web" / "scripts" / "check-bundle-budget.mjs"
SYNTHETIC_SCRIPT = ROOT_DIR / "web" / "scripts" / "synthetic-monitor.mjs"


def test_frontend_production_assets_exist() -> None:
    for path in [
        DOC_PATH,
        PLAYWRIGHT_CONFIG,
        CRITICAL_FLOWS_SPEC,
        PERF_BUDGET,
        BUNDLE_SCRIPT,
        SYNTHETIC_SCRIPT,
    ]:
        assert path.exists(), f"Missing frontend production artifact: {path}"


def test_frontend_perf_doc_contains_required_markers() -> None:
    content = DOC_PATH.read_text(encoding="utf-8")
    required = [
        "## Commands",
        "## Performance Budgets",
        "## Synthetic Monitoring Runtime",
    ]
    for marker in required:
        assert marker in content, f"Missing section in {DOC_PATH}: {marker}"

