"""Compatibility route module for webhook/health endpoints."""

from ...routes.webhooks import health_bp, webhook_bp

__all__ = ["webhook_bp", "health_bp"]

