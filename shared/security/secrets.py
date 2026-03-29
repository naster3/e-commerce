"""Centralized secret resolution for the modular monolith.

Supports:
- Environment variables (development default)
- Docker/Kubernetes file-based secrets via `<NAME>_FILE`
- HashiCorp Vault KV v2
- AWS Secrets Manager
- GCP Secret Manager
"""

from __future__ import annotations

import base64
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

import requests

PRODUCTION_ENVS = {"production", "prod"}
SUPPORTED_SECRET_PROVIDERS = {"env", "vault", "aws-secrets-manager", "gcp-secret-manager"}
EXTERNAL_SECRET_PROVIDERS = {"vault", "aws-secrets-manager", "gcp-secret-manager"}


def _to_bool(raw: Optional[str], default: bool = False) -> bool:
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def is_production_environment(environment: Optional[str] = None) -> bool:
    env = (
        environment
        or os.getenv("APP_ENV")
        or os.getenv("ENVIRONMENT")
        or os.getenv("FLASK_ENV")
        or "development"
    )
    return env.strip().lower() in PRODUCTION_ENVS


def secrets_strict_mode(environment: Optional[str] = None) -> bool:
    """Strict mode defaults to ON in production and OFF in non-production."""
    default = is_production_environment(environment)
    return _to_bool(os.getenv("SECRETS_STRICT"), default=default)


def _normalize_provider(provider: str) -> str:
    return provider.strip().lower()


@dataclass(frozen=True)
class SecretManagerConfig:
    """Configuration for secret lookup."""

    provider: str = "env"
    vault_addr: str = ""
    vault_token: str = ""
    vault_mount: str = "secret"
    vault_namespace: str = ""
    vault_prefix: str = ""
    aws_region: str = ""
    aws_prefix: str = ""
    gcp_project_id: str = ""
    gcp_prefix: str = ""
    timeout_seconds: float = 3.0


class SecretManager:
    """Resolve secrets from local env/files and external secret managers."""

    def __init__(self, config: Optional[SecretManagerConfig] = None):
        self.config = config or SecretManagerConfig(
            provider=os.getenv("SECRETS_PROVIDER", "env"),
            vault_addr=os.getenv("VAULT_ADDR", ""),
            vault_token=os.getenv("VAULT_TOKEN", ""),
            vault_mount=os.getenv("VAULT_MOUNT", "secret"),
            vault_namespace=os.getenv("VAULT_NAMESPACE", ""),
            vault_prefix=os.getenv("VAULT_PREFIX", ""),
            aws_region=os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "")),
            aws_prefix=os.getenv("AWS_SECRETS_PREFIX", ""),
            gcp_project_id=os.getenv("GCP_PROJECT_ID", ""),
            gcp_prefix=os.getenv("GCP_SECRETS_PREFIX", ""),
            timeout_seconds=float(os.getenv("SECRETS_TIMEOUT_SECONDS", "3.0")),
        )
        self._cache: Dict[str, str] = {}
        self._aws_client: Any = None
        self._gcp_client: Any = None
        self._validate_provider_configuration()

    def _provider(self) -> str:
        return _normalize_provider(self.config.provider)

    def _strict_production_mode(self) -> bool:
        return is_production_environment() and secrets_strict_mode()

    def _allow_local_fallback(self) -> bool:
        # In production strict mode we default to NO local env/file fallback.
        default = not self._strict_production_mode()
        return _to_bool(os.getenv("SECRETS_ALLOW_FALLBACK"), default=default)

    def _validate_provider_configuration(self) -> None:
        provider = self._provider()
        if provider not in SUPPORTED_SECRET_PROVIDERS:
            supported = ", ".join(sorted(SUPPORTED_SECRET_PROVIDERS))
            raise ValueError(f"Unsupported SECRETS_PROVIDER '{provider}'. Supported: {supported}")

        if not self._strict_production_mode():
            return

        if provider == "env":
            raise ValueError(
                "SECRETS_PROVIDER=env is not allowed in production strict mode. "
                "Use vault, aws-secrets-manager, or gcp-secret-manager."
            )

        missing: list[str] = []
        if provider == "vault":
            if not self.config.vault_addr:
                missing.append("VAULT_ADDR")
            if not self.config.vault_token:
                missing.append("VAULT_TOKEN")
        elif provider == "aws-secrets-manager":
            if not self.config.aws_region:
                missing.append("AWS_REGION")
        elif provider == "gcp-secret-manager":
            if not self.config.gcp_project_id:
                missing.append("GCP_PROJECT_ID")

        if missing:
            raise ValueError(
                "Invalid secret manager configuration for production strict mode. "
                f"Missing: {', '.join(missing)}"
            )

    def get(self, name: str, default: str = "", required: bool = False) -> str:
        """Get a secret value with provider fallback.

        Resolution order:
        - For `env` provider:
          1) `<NAME>_FILE`
          2) `<NAME>`
          3) default
        - For external providers (`vault`, `aws-secrets-manager`, `gcp-secret-manager`):
          1) external provider value
          2) local fallback (`_FILE`/env) only if `SECRETS_ALLOW_FALLBACK=true`
          3) default
        """
        if name in self._cache:
            return self._cache[name]

        provider = self._provider()
        if provider in EXTERNAL_SECRET_PROVIDERS:
            from_provider = self._read_provider_secret(name)
            if from_provider is not None and from_provider != "":
                self._cache[name] = from_provider
                return from_provider

            if self._allow_local_fallback():
                from_local = self._read_local_secret(name)
                if from_local is not None and from_local != "":
                    self._cache[name] = from_local
                    return from_local

            if required and default == "":
                raise ValueError(
                    f"Missing required secret in provider '{provider}': {name}"
                )
            return default

        from_local = self._read_local_secret(name)
        if from_local is not None and from_local != "":
            self._cache[name] = from_local
            return from_local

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

    def _read_local_secret(self, name: str) -> Optional[str]:
        from_file = self._read_file_secret(name)
        if from_file is not None:
            return from_file

        from_env = os.getenv(name)
        if from_env is None or from_env == "":
            return None
        return from_env

    def _read_file_secret(self, name: str) -> Optional[str]:
        file_var = f"{name}_FILE"
        file_path = os.getenv(file_var)
        if not file_path:
            return None
        content = Path(file_path).read_text(encoding="utf-8").strip()
        return content

    def _read_provider_secret(self, name: str) -> Optional[str]:
        provider = self._provider()
        if provider == "vault":
            return self._read_vault_secret(name)
        if provider == "aws-secrets-manager":
            return self._read_aws_secret(name)
        if provider == "gcp-secret-manager":
            return self._read_gcp_secret(name)
        return None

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

    def _read_aws_secret(self, name: str) -> Optional[str]:
        client = self._get_aws_client()
        secret_id = self._aws_secret_name(name)

        try:
            response = client.get_secret_value(SecretId=secret_id)
        except Exception as exc:  # pragma: no cover - provider-specific behavior
            error_code = (
                getattr(exc, "response", {})
                .get("Error", {})
                .get("Code", "")
            )
            if error_code in {"ResourceNotFoundException", "ResourceNotFound"}:
                return None
            raise

        secret_string = response.get("SecretString")
        if secret_string is not None:
            return str(secret_string)

        secret_binary = response.get("SecretBinary")
        if secret_binary is None:
            return None
        if isinstance(secret_binary, bytes):
            return secret_binary.decode("utf-8")
        return base64.b64decode(secret_binary).decode("utf-8")

    def _read_gcp_secret(self, name: str) -> Optional[str]:
        client = self._get_gcp_client()
        secret_id = self._gcp_secret_name(name)
        resource_name = (
            f"projects/{self.config.gcp_project_id}/secrets/{secret_id}/versions/latest"
        )

        try:
            response = client.access_secret_version(request={"name": resource_name})
        except Exception as exc:  # pragma: no cover - provider-specific behavior
            exc_name = exc.__class__.__name__
            if exc_name in {"NotFound", "SecretNotFound"}:
                return None
            raise

        payload = getattr(response, "payload", None)
        if payload is None:
            return None
        data = getattr(payload, "data", None)
        if data is None:
            return None
        if isinstance(data, bytes):
            return data.decode("utf-8")
        return str(data)

    def _get_aws_client(self) -> Any:
        if self._aws_client is not None:
            return self._aws_client
        try:
            import boto3  # type: ignore
        except ImportError as exc:  # pragma: no cover - dependency guard
            raise RuntimeError(
                "AWS provider selected but boto3 is not installed."
            ) from exc

        kwargs: Dict[str, Any] = {}
        if self.config.aws_region:
            kwargs["region_name"] = self.config.aws_region
        self._aws_client = boto3.client("secretsmanager", **kwargs)
        return self._aws_client

    def _get_gcp_client(self) -> Any:
        if self._gcp_client is not None:
            return self._gcp_client
        try:
            from google.cloud import secretmanager  # type: ignore
        except ImportError as exc:  # pragma: no cover - dependency guard
            raise RuntimeError(
                "GCP provider selected but google-cloud-secret-manager is not installed."
            ) from exc
        self._gcp_client = secretmanager.SecretManagerServiceClient()
        return self._gcp_client

    def _aws_secret_name(self, name: str) -> str:
        prefix = self.config.aws_prefix.strip("/")
        if not prefix:
            return name
        return f"{prefix}/{name}"

    def _gcp_secret_name(self, name: str) -> str:
        prefix = self.config.gcp_prefix.strip()
        if not prefix:
            return name
        return f"{prefix}{name}"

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
        if _normalize_provider(_manager.config.provider) == "env":
            raise ValueError(
                "SECRETS_PROVIDER=env is not allowed in production strict mode. "
                "Use vault, aws-secrets-manager, or gcp-secret-manager."
            )
        return _manager.get(name, default="", required=True)
    return _manager.get(name, default=default_dev, required=False)


def validate_secret_provider_connectivity(
    *,
    probe_secret_name: Optional[str] = None,
    environment: Optional[str] = None,
) -> None:
    """Validate that production uses and can access an external secret provider.

    This is intended for startup preflight checks in staging/production.
    """
    if not (is_production_environment(environment) and secrets_strict_mode(environment)):
        return

    provider = _normalize_provider(_manager.config.provider)
    if provider == "env":
        raise ValueError(
            "SECRETS_PROVIDER=env is not allowed in production strict mode. "
            "Use vault, aws-secrets-manager, or gcp-secret-manager."
        )

    probe_name = probe_secret_name or os.getenv("SECRETS_CONNECTIVITY_PROBE", "JWT_SECRET_KEY")
    _manager.get(probe_name, default="", required=True)
