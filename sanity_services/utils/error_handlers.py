"""Global error handlers for sanity_services."""

from __future__ import annotations

import sys
from pathlib import Path

from utils.response import error_response

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import register_standard_error_handlers


def _response_factory(_error_code: str, message: str, status_code: int):
    return error_response(message=message, status_code=status_code)


def register_error_handlers(app):
    """Register standard HTTP and unexpected-error handlers."""
    register_standard_error_handlers(
        app,
        response_factory=_response_factory,
        code_mappings={
            404: ("NOT_FOUND", "Recurso no encontrado"),
            405: ("METHOD_NOT_ALLOWED", "Metodo no permitido"),
            500: ("INTERNAL_ERROR", "Error interno del servidor"),
        },
        unhandled_error_code="INTERNAL_ERROR",
        unhandled_error_message="Ha ocurrido un error inesperado",
        logger=app.logger,
    )
