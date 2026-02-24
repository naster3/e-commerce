"""
Routes package initialization.
Register all blueprints here.
"""

from .auth import auth_bp


def register_blueprints(app):
    """
    Register all application blueprints.
    
    Args:
        app: Flask application instance
    """
    app.register_blueprint(auth_bp)