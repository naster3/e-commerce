from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import uvicorn

ROOT = Path(__file__).resolve().parents[2]
RUNTIME_DIR = ROOT / ".runtime"
LOGS_DIR = RUNTIME_DIR / "logs"
PID_FILE = RUNTIME_DIR / "run-all.pids.json"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@dataclass(frozen=True)
class ChildSpec:
    name: str
    args: list[str]
    cwd: Path


def _resolve_python_executable(root: Path = ROOT) -> str:
    candidates = [
        root / ".venv" / "Scripts" / "python.exe",
        root / ".venv" / "bin" / "python",
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)

    if sys.executable:
        return sys.executable

    python_path = shutil.which("python") or shutil.which("py")
    if python_path:
        return python_path

    raise RuntimeError("No Python executable available for the development supervisor.")


def _resolve_pnpm_executable() -> str:
    candidates = ["pnpm.cmd", "pnpm"]
    for candidate in candidates:
        resolved = shutil.which(candidate)
        if resolved:
            return resolved

    raise RuntimeError(
        "pnpm is required to run the development stack. Install pnpm and ensure it is in PATH."
    )


def _build_child_specs(root: Path = ROOT) -> list[ChildSpec]:
    pnpm_executable = _resolve_pnpm_executable()
    return [
        ChildSpec(
            name="frontend",
            args=[pnpm_executable, "--dir", str(root / "web"), "dev"],
            cwd=root,
        ),
        ChildSpec(
            name="sanity",
            args=[pnpm_executable, "--dir", str(root / "sanity"), "dev"],
            cwd=root,
        ),
    ]


def _spawn(name: str, args: list[str], *, cwd: Path) -> dict[str, object]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    stdout_path = LOGS_DIR / f"{name}.out.log"
    stderr_path = LOGS_DIR / f"{name}.err.log"
    stdout_handle = stdout_path.open("w", encoding="utf-8")
    stderr_handle = stderr_path.open("w", encoding="utf-8")
    proc = subprocess.Popen(
        args,
        cwd=str(cwd),
        stdout=stdout_handle,
        stderr=stderr_handle,
    )
    return {
        "name": name,
        "pid": proc.pid,
        "command": subprocess.list2cmdline(args),
        "cwd": str(cwd),
        "stdout": str(stdout_path),
        "stderr": str(stderr_path),
        "_proc": proc,
        "_stdout_handle": stdout_handle,
        "_stderr_handle": stderr_handle,
    }


def _write_pid_file(children: list[dict[str, object]]) -> None:
    python_executable = _resolve_python_executable()
    services = [
        {
            "name": "monolith",
            "pid": os.getpid(),
            "command": subprocess.list2cmdline([python_executable, Path(__file__).name]),
            "cwd": str(ROOT),
            "stdout": str(LOGS_DIR / "monolith.out.log"),
            "stderr": str(LOGS_DIR / "monolith.err.log"),
        }
    ]
    for child in children:
        services.append(
            {
                "name": child["name"],
                "pid": child["pid"],
                "command": child["command"],
                "cwd": child["cwd"],
                "stdout": child["stdout"],
                "stderr": child["stderr"],
            }
        )
    payload = {"startedAt": datetime.now().astimezone().isoformat(), "services": services}
    PID_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _shutdown(children: list[dict[str, object]]) -> None:
    for child in children:
        proc = child["_proc"]
        if proc.poll() is None:
            proc.terminate()
    for child in children:
        proc = child["_proc"]
        if proc.poll() is None:
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
        child["_stdout_handle"].close()
        child["_stderr_handle"].close()


def _prepare_monolith_environment() -> None:
    os.environ["MONOLITH_DEBUG"] = "false"
    os.environ["MONOLITH_PORT"] = "5000"
    os.environ["MONOLITH_HOST"] = "127.0.0.1"
    # Avoid eager bootstrap during import so the supervisor can write its PID
    # file before the gateway starts loading every mounted service.
    os.environ.setdefault("MONOLITH_EAGER_APP_BOOTSTRAP", "false")
    jwt_secret_key = os.environ.get("JWT_SECRET_KEY") or "dev-monolith-jwt-secret-change-this"
    os.environ["JWT_SECRET_KEY"] = jwt_secret_key
    os.environ.setdefault("JWT_SECRET", jwt_secret_key)
    os.environ.setdefault("SECRET_KEY", jwt_secret_key)
    os.environ.setdefault("JWT_ALGORITHM", "HS256")
    notification_key = os.environ.get("NOTIFICATION_WEBHOOK_API_KEY") or "dev-monolith-webhook-key"
    os.environ["NOTIFICATION_WEBHOOK_API_KEY"] = notification_key
    os.environ.setdefault("ALLOWED_WEBHOOK_KEYS", f"payments:{notification_key}")


def main() -> int:
    _prepare_monolith_environment()
    from monolith_fastapi.app import application

    children = [_spawn(spec.name, spec.args, cwd=spec.cwd) for spec in _build_child_specs(ROOT)]
    _write_pid_file(children)

    def _handle_signal(_signum, _frame):
        _shutdown(children)
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    try:
        uvicorn.run(application, host="127.0.0.1", port=5000, reload=False)
        return 0
    finally:
        _shutdown(children)


if __name__ == "__main__":
    raise SystemExit(main())
