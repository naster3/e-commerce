from __future__ import annotations

import importlib
import sys
from pathlib import Path

from alembic import context as alembic_context
from shared.runtime import load_module_from_file


ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT / "order-service" / "alembic" / "env.py"


def _load_module(module_name: str, file_path: Path):
    sys.modules.pop(module_name, None)
    return load_module_from_file(module_name, file_path, reuse_existing=False)


def test_order_alembic_env_ignores_preloaded_conflicting_config(monkeypatch):
    monkeypatch.setenv("ORDER_ALEMBIC_SKIP_RUN", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.syspath_prepend(str(ROOT / "notification-service"))

    sys.modules.pop("config", None)

    preloaded_config = importlib.import_module("config")

    class DummyConfig:
        config_file_name = None

        def set_main_option(self, *_args, **_kwargs):
            return None

    monkeypatch.setattr(alembic_context, "config", DummyConfig(), raising=False)

    module = _load_module("test_order_alembic_env_module", ENV_PATH)

    assert "orders_dev.db" in module.DATABASE_URL
    assert module.target_metadata is not None
    assert sys.modules.get("config") is preloaded_config
