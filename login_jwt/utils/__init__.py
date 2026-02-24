"""
Utils package initialization.
"""

from .helpers import (
    validate_email,
    validate_password_strength,
    get_pagination_params,
    get_sort_params,
    parse_bool_param,
    get_utc_now,
    format_datetime,
    sanitize_filename,
    truncate_string,
    generate_response,
    calculate_completion_percentage
)

from .decorators import (
    admin_required,
    verified_required,
    active_user_required,
    rate_limit,
    validate_content_type,
    log_activity
)

from .error_handlers import register_error_handlers

__all__ = [
    # Helpers
    'validate_email',
    'validate_password_strength',
    'get_pagination_params',
    'get_sort_params',
    'parse_bool_param',
    'get_utc_now',
    'format_datetime',
    'sanitize_filename',
    'truncate_string',
    'generate_response',
    'calculate_completion_percentage',
    
    # Decorators
    'admin_required',
    'verified_required',
    'active_user_required',
    'rate_limit',
    'validate_content_type',
    'log_activity',
    
    # Error Handlers
    'register_error_handlers'
]