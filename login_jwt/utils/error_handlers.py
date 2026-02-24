"""Global error handlers for auth service."""

from __future__ import annotations

import sys
from pathlib import Path

from jwt.exceptions import DecodeError, ExpiredSignatureError
from sqlalchemy.exc import SQLAlchemyError

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import error_response, register_standard_error_handlers


def register_error_handlers(app):
    """Register all error handlers with the Flask app."""

    @app.errorhandler(400)
    def bad_request(error):
        message = str(error)
        if message == (
            "400 Bad Request: The browser (or proxy) sent a request that this server "
            "could not understand."
        ):
            message = "The request is invalid"
        return error_response(error="BAD_REQUEST", message=message, status_code=400)

    register_standard_error_handlers(
        app,
        code_mappings={
            401: (
                "UNAUTHORIZED",
                "Authentication is required to access this resource",
            ),
            403: (
                "FORBIDDEN",
                "You do not have permission to access this resource",
            ),
            404: ("NOT_FOUND", "The requested resource was not found"),
            405: (
                "METHOD_NOT_ALLOWED",
                "The method is not allowed for the requested URL",
            ),
            409: ("CONFLICT", "Resource conflict"),
            422: (
                "UNPROCESSABLE_ENTITY",
                "The request was well-formed but contains invalid data",
            ),
            500: (
                "INTERNAL_SERVER_ERROR",
                "An unexpected error occurred. Please try again later.",
            ),
        },
        unhandled_error_code="INTERNAL_SERVER_ERROR",
        unhandled_error_message="An unexpected error occurred. Please try again later.",
        logger=app.logger,
    )

    @app.errorhandler(ExpiredSignatureError)
    def handle_expired_token(_error):
        return error_response(
            error="TOKEN_EXPIRED",
            message="The authentication token has expired. Please login again.",
            status_code=401,
        )

    @app.errorhandler(DecodeError)
    def handle_invalid_token(_error):
        return error_response(
            error="INVALID_TOKEN",
            message="The authentication token is invalid",
            status_code=401,
        )

    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(error):
        app.logger.error("Database error: %s", error)
        return error_response(
            error="DATABASE_ERROR",
            message="A database error occurred. Please try again later.",
            status_code=500,
        )
