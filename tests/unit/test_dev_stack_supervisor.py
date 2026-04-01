from __future__ import annotations

import sys
from pathlib import Path

from scripts.dev import dev_stack_supervisor as supervisor


def test_resolve_python_executable_falls_back_to_current_interpreter(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "executable", "C:\\Python313\\python.exe")

    resolved = supervisor._resolve_python_executable(tmp_path)

    assert resolved == "C:\\Python313\\python.exe"


def test_build_child_specs_uses_real_dev_servers(monkeypatch):
    monkeypatch.setattr(supervisor, "_resolve_pnpm_executable", lambda: "C:\\pnpm\\pnpm.cmd")

    specs = supervisor._build_child_specs(Path("C:/repo"))

    assert [(spec.name, spec.args[0], spec.args[-1]) for spec in specs] == [
        ("frontend", "C:\\pnpm\\pnpm.cmd", "dev"),
        ("sanity", "C:\\pnpm\\pnpm.cmd", "dev"),
    ]
    assert specs[0].args[1:3] == ["--dir", str(Path("C:/repo") / "web")]
    assert specs[1].args[1:3] == ["--dir", str(Path("C:/repo") / "sanity")]


def test_prepare_monolith_environment_disables_eager_bootstrap(monkeypatch):
    monkeypatch.delenv("MONOLITH_EAGER_APP_BOOTSTRAP", raising=False)
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    monkeypatch.delenv("JWT_SECRET", raising=False)
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("NOTIFICATION_WEBHOOK_API_KEY", raising=False)
    monkeypatch.delenv("ALLOWED_WEBHOOK_KEYS", raising=False)

    supervisor._prepare_monolith_environment()

    assert supervisor.os.environ["MONOLITH_EAGER_APP_BOOTSTRAP"] == "false"
    assert supervisor.os.environ["MONOLITH_PORT"] == "5000"
    assert supervisor.os.environ["MONOLITH_HOST"] == "127.0.0.1"
    assert supervisor.os.environ["JWT_SECRET_KEY"] == "dev-monolith-jwt-secret-change-this"
    assert supervisor.os.environ["JWT_SECRET"] == "dev-monolith-jwt-secret-change-this"
    assert supervisor.os.environ["SECRET_KEY"] == "dev-monolith-jwt-secret-change-this"
    assert supervisor.os.environ["ALLOWED_WEBHOOK_KEYS"] == "payments:dev-monolith-webhook-key"
