"""Centralized secret resolution for the modular monolith.

Supports:
- Environment variables (default)
- Docker/Kubernetes file-based secrets via `<NAME>_FILE`
- HashiCorp Vault KV v2 (optional)
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import requests

PRODUCTION_ENVS = {"production", "prod"}


def _to_bool(raw: Optional[str], default: bool = False) -> bool:
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def is_production_environment(environment: Optional[str] = None) -> bool:
    env = (
        environment
        or os.getenv("ENVIRONMENT")
        or os.getenv("FLASK_ENV")
        or os.getenv("APP_ENV")
        or "development"
    )
    return env.strip().lower() in PRODUCTION_ENVS


def secrets_strict_mode(environment: Optional[str] = None) -> bool:
    """Strict mode defaults to ON in production and OFF in non-production."""
    default = is_production_environment(environment)
    return _to_bool(os.getenv("SECRETS_STRICT"), default=default)


@dataclass(frozen=True)
class SecretManagerConfig:
    """Configuration for secret lookup."""

    provider: str = "env"
    vault_addr: str = ""
    vault_token: str = ""
    vault_mount: str = "secret"
    vault_namespace: str = ""
    vault_prefix: str = ""
    timeout_seconds: float = 3.0


class SecretManager:
    """Resolve secrets from env/files and optionally Vault."""

    def __init__(self, config: Optional[SecretManagerConfig] = None):
        self.config = config or SecretManagerConfig(
            provider=os.getenv("SECRETS_PROVIDER", "env"),
            vault_addr=os.getenv("VAULT_ADDR", ""),
            vault_token=os.getenv("VAULT_TOKEN", ""),
            vault_mount=os.getenv("VAULT_MOUNT", "secret"),
            vault_namespace=os.getenv("VAULT_NAMESPACE", ""),
            vault_prefix=os.getenv("VAULT_PREFIX", ""),
            timeout_seconds=float(os.getenv("SECRETS_TIMEOUT_SECONDS", "3.0")),
        )
        self._cache: Dict[str, str] = {}

    def get(self, name: str, default: str = "", required: bool = False) -> str:
        """Get a secret value with provider fallback.

        Resolution order:
        1) `<NAME>_FILE` (file content)
        2) `<NAME>` env variable
        3) Vault lookup (if provider is `vault`)
        4) default
        """
        if name in self._cache:
            return self._cache[name]

        from_file = self._read_file_secret(name)
        if from_file is not None:
            self._cache[name] = from_file
            return from_file

        from_env = os.getenv(name)
        if from_env is not None and from_env != "":
            self._cache[name] = from_env
            return from_env

        if self.config.provider.lower() == "vault":
            from_vault = self._read_vault_secret(name)
            if from_vault is not None:
                self._cache[name] = from_vault
                return from_vault

        if required and default == "":
            raise ValueError(f"Missing required secret: {name}")
        return default

    def get_json(self, name: str, default: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        """Read a JSON object secret into a dict[str, str]."""
        raw = self.get(name, default="")
        if not raw:
            return dict(default or {})
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError(f"Secret {name} must be a JSON object")
        normalized: Dict[str, str] = {}
        for key, value in payload.items():
            if value is None:
                continue
            normalized[str(key)] = str(value)
        return normalized

    def _read_file_secret(self, name: str) -> Optional[str]:
        file_var = f"{name}_FILE"
        file_path = os.getenv(file_var)
        if not file_path:
            return None
        content = Path(file_path).read_text(encoding="utf-8").strip()
        return content

    def _read_vault_secret(self, name: str) -> Optional[str]:
        if not self.config.vault_addr or not self.config.vault_token:
            return None

        secret_path = self._vault_secret_path(name)
        url = f"{self.config.vault_addr.rstrip('/')}/v1/{self.config.vault_mount}/data/{secret_path}"
        headers = {"X-Vault-Token": self.config.vault_token}
        if self.config.vault_namespace:
            headers["X-Vault-Namespace"] = self.config.vault_namespace

        response = requests.get(url, headers=headers, timeout=self.config.timeout_seconds)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        body = response.json()
        data = body.get("data", {}).get("data", {})
        value = data.get(name)
        return str(value) if value is not None else None

    def _vault_secret_path(self, name: str) -> str:
        prefix = self.config.vault_prefix.strip("/")
        tail = name.lower()
        if prefix:
            return f"{prefix}/{tail}"
        return tail


_manager = SecretManager()


def get_secret(name: str, default: str = "", required: bool = False) -> str:
    return _manager.get(name, default=default, required=required)


def get_secret_json(name: str, default: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    return _manager.get_json(name, default=default)


def get_secret_strict(
    name: str,
    *,
    default_dev: str = "",
    environment: Optional[str] = None,
) -> str:
    """Get secret with production-aware strict behavior.

    In production + strict mode:
    - secret is required
    In non-production:
    - falls back to `default_dev`
    """
    if is_production_environment(environment) and secrets_strict_mode(environment):
        return _manager.get(name, default="", required=True)
    return _manager.get(name, default=default_dev, required=False)
