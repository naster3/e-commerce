"""Utilities to format HTTP responses."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import error_envelope, success_envelope


def success_response(data=None, message="Success", status_code=200, metadata=None):
    """Format a success response."""
    return success_envelope(
        data=data,
        message=message,
        status_code=status_code,
        metadata=metadata,
    )


def error_response(message="Error", status_code=500, errors=None):
    """Format an error response."""
    return error_envelope(
        message=message,
        status_code=status_code,
        errors=errors,
    )
