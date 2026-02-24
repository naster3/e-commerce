"""Preflight check for production secret manager connectivity."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security.secrets import validate_secret_provider_connectivity


def main() -> int:
    env = os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or "development"
    probe = os.getenv("SECRETS_CONNECTIVITY_PROBE", "JWT_SECRET_KEY")
    try:
        validate_secret_provider_connectivity(
            probe_secret_name=probe,
            environment=env,
        )
    except Exception as exc:
        print(f"[secrets-preflight] FAILED: {exc}")
        return 1
    print("[secrets-preflight] OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
