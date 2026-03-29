from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import uvicorn

ROOT = Path(__file__).resolve().parents[2]
RUNTIME_DIR = ROOT / ".runtime"
LOGS_DIR = RUNTIME_DIR / "logs"
PID_FILE = RUNTIME_DIR / "run-all.pids.json"
PYTHON_EXE = ROOT / ".venv" / "Scripts" / "python.exe"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _spawn(name: str, args: list[str]) -> dict[str, object]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    stdout_path = LOGS_DIR / f"{name}.out.log"
    stderr_path = LOGS_DIR / f"{name}.err.log"
    stdout_handle = stdout_path.open("w", encoding="utf-8")
    stderr_handle = stderr_path.open("w", encoding="utf-8")
    proc = subprocess.Popen(
        [str(PYTHON_EXE), *args],
        cwd=str(ROOT),
        stdout=stdout_handle,
        stderr=stderr_handle,
    )
    return {
        "name": name,
        "pid": proc.pid,
        "command": " ".join([str(PYTHON_EXE), *args]),
        "cwd": str(ROOT),
        "stdout": str(stdout_path),
        "stderr": str(stderr_path),
        "_proc": proc,
        "_stdout_handle": stdout_handle,
        "_stderr_handle": stderr_handle,
    }


def _write_pid_file(children: list[dict[str, object]]) -> None:
    services = [
        {
            "name": "monolith",
            "pid": os.getpid(),
            "command": f"{PYTHON_EXE} {Path(__file__).name}",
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


def main() -> int:
    os.environ["MONOLITH_DEBUG"] = "false"
    os.environ["MONOLITH_PORT"] = "5000"
    os.environ["MONOLITH_HOST"] = "127.0.0.1"
    jwt_secret_key = os.environ.get("JWT_SECRET_KEY") or "dev-monolith-jwt-secret-change-this"
    os.environ["JWT_SECRET_KEY"] = jwt_secret_key
    os.environ.setdefault("JWT_SECRET", jwt_secret_key)
    os.environ.setdefault("SECRET_KEY", jwt_secret_key)
    os.environ.setdefault("JWT_ALGORITHM", "HS256")
    notification_key = os.environ.get("NOTIFICATION_WEBHOOK_API_KEY") or "dev-monolith-webhook-key"
    os.environ["NOTIFICATION_WEBHOOK_API_KEY"] = notification_key
    os.environ.setdefault("ALLOWED_WEBHOOK_KEYS", f"payments:{notification_key}")
    from monolith_fastapi.app import application

    children = [
        _spawn("frontend", [str(ROOT / ".runtime" / "spa_server.py")]),
        _spawn(
            "sanity",
            ["-m", "http.server", "3333", "--bind", "127.0.0.1", "--directory", str(ROOT / "sanity" / "dist")],
        ),
    ]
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
