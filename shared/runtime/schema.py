"""Schema bootstrap guardrails for runtime environments."""

from __future__ import annotations

import os

from .flags import to_bool


NON_PROD_ENVS = {"development", "dev", "testing", "test", "local"}
PROD_ENVS = {"production", "prod"}


def should_auto_create_schema(
    environment: str | None,
    *,
    service_flag: str | None = None,
    global_flag: str = "AUTO_CREATE_SCHEMA",
    default_non_prod: bool = True,
) -> bool:
    """
    Decide if ORM auto schema bootstrap is allowed.

    Priority:
    1) Explicit service flag (e.g. PAYMENT_AUTO_CREATE_SCHEMA)
    2) Explicit global flag (AUTO_CREATE_SCHEMA)
    3) Environment defaults (enabled only for non-prod by default)
    """
    for flag in (service_flag, global_flag):
        if not flag:
            continue
        raw = os.getenv(flag)
        if raw is not None:
            return to_bool(raw)

    env = (environment or "").strip().lower()
    if env in PROD_ENVS:
        return False
    if env in NON_PROD_ENVS:
        return default_non_prod
    return False
