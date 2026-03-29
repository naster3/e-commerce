"""Helpers for Prometheus metric registration across monolith modules."""

from __future__ import annotations

from typing import Any


def register_app_info_metric(
    metrics: Any,
    *,
    service_name: str,
    version: str,
) -> None:
    """Register `app_info` metric while tolerating duplicate registration.

    When multiple mounted service apps share the same process, the global
    Prometheus registry can already contain `app_info`. In that case we skip
    re-registration and keep service startup running.
    """
    try:
        metrics.info("app_info", service_name, version=version)
    except ValueError as exc:
        if "Duplicated timeseries" not in str(exc):
            raise
