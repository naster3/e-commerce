"""Contract tests for DB migration policy and baseline artifacts."""

from __future__ import annotations

import json
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
DOCS_DIR = ROOT_DIR / "docs" / "db"
MANIFEST_PATH = DOCS_DIR / "migration_manifest.json"
EXPECTED_SERVICES = {
    "login_jwt",
    "notification-service",
    "shooping",
    "order-service",
    "payment-service",
}


def test_db_policy_docs_exist() -> None:
    assert (DOCS_DIR / "MIGRATION_POLICY.md").exists()
    assert (DOCS_DIR / "BASELINE_PRODUCTION.md").exists()
    assert (DOCS_DIR / "ROLLBACK_STRATEGY.md").exists()


def test_migration_manifest_is_complete_and_files_exist() -> None:
    assert MANIFEST_PATH.exists()
    payload = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert payload.get("policy_version") == "1.0.0"

    services = payload.get("services", {})
    assert set(services.keys()) == EXPECTED_SERVICES

    for service_name, service_info in services.items():
        assert service_info.get("migration_tool"), f"{service_name} missing migration_tool"
        assert service_info.get("baseline_version"), f"{service_name} missing baseline_version"

        baseline_file = ROOT_DIR / service_info["baseline_file"]
        assert baseline_file.exists(), f"{service_name} baseline file not found: {baseline_file}"

        rollback_file = service_info.get("rollback_file")
        if rollback_file:
            assert (ROOT_DIR / rollback_file).exists(), (
                f"{service_name} rollback file not found: {rollback_file}"
            )


def test_runtime_auto_create_is_guarded_for_services_with_orm_bootstrap() -> None:
    guarded_apps = {
        "payment-service/app/app.py": "PAYMENT_AUTO_CREATE_SCHEMA",
        "notification-service/app.py": "NOTIFICATION_AUTO_CREATE_SCHEMA",
        "shooping/app.py": "SHOPPING_AUTO_CREATE_SCHEMA",
        "login_jwt/app.py": "AUTH_AUTO_CREATE_SCHEMA",
    }

    for rel_path, service_flag in guarded_apps.items():
        content = (ROOT_DIR / rel_path).read_text(encoding="utf-8")
        assert "should_auto_create_schema(" in content, f"{rel_path} missing schema guard helper"
        assert service_flag in content, f"{rel_path} missing {service_flag} guard"
