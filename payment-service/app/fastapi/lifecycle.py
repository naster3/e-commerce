"""Runtime lifecycle helpers for the FastAPI payment service."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from shared.runtime import RuntimeLifecycle

from ..utils import cleanup_db
from ..utils.runtime import bootstrap_background_workers, shutdown_background_workers


def build_runtime_lifecycle(*, logger: logging.Logger) -> RuntimeLifecycle:
    return RuntimeLifecycle(
        extension_key="runtime_state",
        bootstrap=lambda: bootstrap_background_workers(logger=logger),
        shutdown=lambda state: shutdown_background_workers(state, logger=logger),
        logger=logger,
    )


def build_lifespan(runtime_lifecycle: RuntimeLifecycle):
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        runtime_lifecycle.start(app)
        try:
            yield
        finally:
            runtime_lifecycle.stop()
            cleanup_db()

    return lifespan
