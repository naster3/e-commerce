"""Shared HTTP helpers for modular services."""

from .middleware import (
    current_trace_id,
    error_response,
    register_fallback_error_handler,
    register_trace_middleware,
)
from .error_handlers import register_standard_error_handlers
from .requests import get_json_dict_or_empty, parse_int_query_param, parse_json_body
from .responses import error_envelope, success_envelope

__all__ = [
    "current_trace_id",
    "error_response",
    "error_envelope",
    "get_json_dict_or_empty",
    "parse_int_query_param",
    "parse_json_body",
    "register_fallback_error_handler",
    "register_standard_error_handlers",
    "register_trace_middleware",
    "success_envelope",
]
