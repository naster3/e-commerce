"""Contract checks for performance/load testing artifacts."""

from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
LOAD_DOC = ROOT_DIR / "docs" / "performance" / "LOAD_TESTING.md"
LOAD_TEST = ROOT_DIR / "tests" / "load" / "test_monolith_load_resilience.py"


def test_load_testing_documentation_exists() -> None:
    assert LOAD_DOC.exists(), f"Missing load testing guide: {LOAD_DOC}"


def test_load_testing_suite_exists() -> None:
    assert LOAD_TEST.exists(), f"Missing load test suite: {LOAD_TEST}"


def test_load_doc_contains_required_sections() -> None:
    content = LOAD_DOC.read_text(encoding="utf-8")
    required = [
        "## Command",
        "## Thresholds (env configurable)",
        "## Runtime Tuning Knobs",
        "## Practical Tuning Process",
    ]
    for marker in required:
        assert marker in content, f"Missing section in {LOAD_DOC}: {marker}"
