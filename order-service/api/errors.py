"""Centralized API error handling for order service."""

import sys
from pathlib import Path

from pydantic import ValidationError

from domain.exceptions import DomainException

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import error_response, register_standard_error_handlers


def register_error_handlers(app):
    """Register Flask error handlers."""

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return error_response(
            error="VALIDATION_ERROR",
            message="Datos de entrada invalidos",
            status_code=400,
            details=error.errors(),
        )

    @app.errorhandler(DomainException)
    def handle_domain_exception(error):
        return error_response(
            error=error.__class__.__name__.upper(),
            message=str(error),
            status_code=409,
        )

    @app.errorhandler(ValueError)
    def handle_value_error(error):
        return error_response(error="VALUE_ERROR", message=str(error), status_code=400)

    register_standard_error_handlers(
        app,
        code_mappings={
            404: ("NOT_FOUND", "Recurso no encontrado"),
            405: ("METHOD_NOT_ALLOWED", "Metodo HTTP no permitido"),
            500: ("INTERNAL_SERVER_ERROR", "Error interno del servidor"),
        },
        unhandled_error_code="INTERNAL_SERVER_ERROR",
        unhandled_error_message="Ha ocurrido un error inesperado",
        logger=app.logger,
    )
