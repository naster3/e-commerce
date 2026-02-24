"""
Helper functions and utilities.
"""

import re
from datetime import datetime, timezone
from flask import request


def validate_email(email):
    """
    Validate email format using regex.
    
    Args:
        email (str): Email address to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password_strength(password):
    """
    Validate password strength.
    
    Args:
        password (str): Password to validate
        
    Returns:
        tuple: (is_valid: bool, errors: list)
    """
    errors = []
    
    if len(password) < 8:
        errors.append('Password must be at least 8 characters long')
    
    if not re.search(r'[A-Z]', password):
        errors.append('Password must contain at least one uppercase letter')
    
    if not re.search(r'[a-z]', password):
        errors.append('Password must contain at least one lowercase letter')
    
    if not re.search(r'\d', password):
        errors.append('Password must contain at least one number')
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append('Password should contain at least one special character')
    
    return len(errors) == 0, errors


def get_pagination_params(default_per_page=10, max_per_page=100):
    """
    Extract and validate pagination parameters from request.
    
    Args:
        default_per_page (int): Default items per page
        max_per_page (int): Maximum items per page
        
    Returns:
        tuple: (page: int, per_page: int)
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', default_per_page, type=int)
    
    # Ensure page is at least 1
    page = max(1, page)
    
    # Limit per_page to max
    per_page = min(per_page, max_per_page)
    per_page = max(1, per_page)
    
    return page, per_page


def get_sort_params(valid_fields, default_field='created_at', default_order='desc'):
    """
    Extract and validate sorting parameters from request.
    
    Args:
        valid_fields (list): List of valid field names for sorting
        default_field (str): Default field to sort by
        default_order (str): Default sort order ('asc' or 'desc')
        
    Returns:
        tuple: (sort_field: str, sort_order: str)
    """
    sort_by = request.args.get('sort_by', default_field)
    sort_order = request.args.get('sort_order', default_order).lower()
    
    # Validate sort field
    if sort_by not in valid_fields:
        sort_by = default_field
    
    # Validate sort order
    if sort_order not in ['asc', 'desc']:
        sort_order = default_order
    
    return sort_by, sort_order


def parse_bool_param(param_name, default=None):
    """
    Parse a boolean parameter from request args.
    
    Args:
        param_name (str): Parameter name
        default: Default value if parameter not present
        
    Returns:
        bool or None: Parsed boolean value
    """
    value = request.args.get(param_name)
    
    if value is None:
        return default
    
    if value.lower() in ['true', '1', 'yes', 'on']:
        return True
    elif value.lower() in ['false', '0', 'no', 'off']:
        return False
    
    return default


def get_utc_now():
    """
    Get current UTC datetime with timezone info.
    
    Returns:
        datetime: Current UTC datetime
    """
    return datetime.now(timezone.utc)


def format_datetime(dt, format_str='%Y-%m-%d %H:%M:%S'):
    """
    Format datetime object to string.
    
    Args:
        dt (datetime): Datetime object
        format_str (str): Format string
        
    Returns:
        str: Formatted datetime string or None
    """
    if dt is None:
        return None
    return dt.strftime(format_str)


def sanitize_filename(filename):
    """
    Sanitize filename by removing dangerous characters.
    
    Args:
        filename (str): Original filename
        
    Returns:
        str: Sanitized filename
    """
    # Remove path separators and dangerous characters
    filename = re.sub(r'[/\\]', '', filename)
    filename = re.sub(r'[^\w\s.-]', '', filename)
    return filename.strip()


def truncate_string(text, max_length=100, suffix='...'):
    """
    Truncate a string to a maximum length.
    
    Args:
        text (str): Text to truncate
        max_length (int): Maximum length
        suffix (str): Suffix to add if truncated
        
    Returns:
        str: Truncated string
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def generate_response(data=None, message=None, status='success', status_code=200):
    """
    Generate a standardized API response.
    
    Args:
        data: Response data
        message (str): Response message
        status (str): Response status
        status_code (int): HTTP status code
        
    Returns:
        tuple: (response_dict, status_code)
    """
    response = {
        'status': status,
    }
    
    if message:
        response['message'] = message
    
    if data is not None:
        response['data'] = data
    
    return response, status_code


def calculate_completion_percentage(completed, total):
    """
    Calculate completion percentage.
    
    Args:
        completed (int): Number of completed items
        total (int): Total number of items
        
    Returns:
        float: Completion percentage (0-100)
    """
    if total == 0:
        return 0.0
    return round((completed / total) * 100, 2)