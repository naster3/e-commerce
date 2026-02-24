"""Shared error-handler registration helpers for Flask services."""

from __future__ import annotations

import logging
from typing import Any, Callable

from werkzeug.exceptions import HTTPException

from .middleware import error_response

ResponseFactory = Callable[[str, str, int], tuple[Any, int]]


def _default_response_factory(error_code: str, message: str, status_code: int):
    return error_response(error=error_code, message=message, status_code=status_code)


def register_standard_error_handlers(
    app,
    *,
    response_factory: ResponseFactory | None = None,
    code_mappings: dict[int, tuple[str, str]] | None = None,
    include_http_exception: bool = True,
    include_unhandled_exception: bool = True,
    unhandled_error_code: str = "INTERNAL_ERROR",
    unhandled_error_message: str = "Unexpected server error",
    logger: logging.Logger | None = None,
) -> None:
    """
    Register a consistent baseline of Flask error handlers.

    Args:
        response_factory:
            Builder called as (error_code, message, status_code). Defaults to
            shared `error_response`.
        code_mappings:
            HTTP status -> (error_code, message) map for direct code handlers.
    """
    factory = response_factory or _default_response_factory
    mappings = code_mappings or {
        404: ("NOT_FOUND", "Resource not found"),
        405: ("METHOD_NOT_ALLOWED", "Method not allowed"),
        500: ("INTERNAL_ERROR", "Internal server error"),
    }

    for status_code, (error_code, message) in mappings.items():
        app.register_error_handler(
            status_code,
            lambda _error, ec=error_code, msg=message, sc=status_code: factory(ec, msg, sc),
        )

    if include_http_exception:

        @app.errorhandler(HTTPException)
        def _handle_http_exception(error: HTTPException):
            normalized_error = error.name.upper().replace(" ", "_")
            description = (
                error.description
                if isinstance(error.description, str)
                else "Unexpected HTTP error"
            )
            return factory(normalized_error, description, error.code or 500)

    if include_unhandled_exception:
        log = logger or app.logger

        @app.errorhandler(Exception)
        def _handle_unexpected_exception(error: Exception):
            log.error("Unhandled exception: %s", error, exc_info=True)
            return factory(unhandled_error_code, unhandled_error_message, 500)
