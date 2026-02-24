"""
Custom decorators for the Flask application.
"""

from functools import wraps
from flask import current_app
from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from core.extensions import db
from domain.entities import User


def admin_required():
    """
    Decorator to require admin privileges.
    Add is_admin field to User model to use this.
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            user = db.session.get(User, current_user_id)
            
            if not user:
                return jsonify({'message': 'User not found'}), 404
            
            # Uncomment this when you add is_admin field to User model
            # if not user.is_admin:
            #     return jsonify({'message': 'Admin privileges required'}), 403
            
            return fn(*args, **kwargs)
        return decorator
    return wrapper


def verified_required():
    """
    Decorator to require verified email.
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            user = db.session.get(User, current_user_id)
            
            if not user:
                return jsonify({'message': 'User not found'}), 404
            
            if not user.is_verified:
                return jsonify({
                    'message': 'Email verification required',
                    'verified': False
                }), 403
            
            return fn(*args, **kwargs)
        return decorator
    return wrapper


def active_user_required():
    """
    Decorator to ensure user account is active.
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            user = db.session.get(User, current_user_id)
            
            if not user:
                return jsonify({'message': 'User not found'}), 404
            
            if not user.is_active:
                return jsonify({
                    'message': 'Account is inactive. Please contact support.',
                    'active': False
                }), 403
            
            return fn(*args, **kwargs)
        return decorator
    return wrapper


def rate_limit(max_requests=10, window_seconds=60):
    """
    Simple rate limiting decorator.
    Note: This is a basic implementation. For production, use Flask-Limiter.
    
    Args:
        max_requests (int): Maximum number of requests allowed
        window_seconds (int): Time window in seconds
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            # This is a placeholder for rate limiting logic
            # In production, use Flask-Limiter or Redis-based rate limiting
            return fn(*args, **kwargs)
        return decorator
    return wrapper


def validate_content_type(content_type='application/json'):
    """
    Decorator to validate request content type.
    
    Args:
        content_type (str): Expected content type
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            if request.method in ['POST', 'PUT', 'PATCH']:
                if not request.is_json:
                    return jsonify({
                        'message': f'Content-Type must be {content_type}'
                    }), 415
            return fn(*args, **kwargs)
        return decorator
    return wrapper


def log_activity(activity_type):
    """
    Decorator to log user activity.
    
    Args:
        activity_type (str): Type of activity to log
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            # Execute the function
            result = fn(*args, **kwargs)
            
            # Log the activity (implement your logging logic here)
            try:
                verify_jwt_in_request(optional=True)
                user_id = get_jwt_identity()
                if user_id:
                    # You can implement activity logging here
                    # Example: Save to database or external logging service
                    pass
            except Exception as exc:
                current_app.logger.debug("Activity logging skipped: %s", exc)
            
            return result
        return decorator
    return wrapper
