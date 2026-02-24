"""
Main Flask application factory.
Authentication Microservice with JWT.
"""

import os
import sys
from pathlib import Path
from flask import Flask, jsonify
from prometheus_flask_exporter import PrometheusMetrics
from core.config import get_config
from core.extensions import init_extensions, db
from routes import register_blueprints
from utils.error_handlers import register_error_handlers

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import register_trace_middleware
from shared.runtime import should_auto_create_schema


def create_app(config_name=None):
    """
    Application factory pattern.
    
    Args:
        config_name (str): Configuration environment (development, testing, production)
        
    Returns:
        Flask: Configured Flask application
    """
    app = Flask(__name__)
    register_trace_middleware(app, "auth-service")
    PrometheusMetrics(app).info("app_info", "Auth Service", version="2.0")
    
    # Load configuration
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'production')
    
    config_class = get_config(config_name)
    app.config.from_object(config_class)
    
    # Initialize extensions
    init_extensions(app)
    
    # Register blueprints
    register_blueprints(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Create database tables
    with app.app_context():
        if should_auto_create_schema(
            config_name,
            service_flag="AUTH_AUTO_CREATE_SCHEMA",
        ):
            db.create_all()
    
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint."""
        return jsonify({
            'status': 'healthy',
            'service': 'Authentication Microservice',
            'version': '2.0'
        }), 200
    
    @app.route('/', methods=['GET'])
    def index():
        """Root endpoint with API information."""
        return jsonify({
            'message': 'Authentication Microservice with JWT',
            'version': '2.0',
            'service': 'auth-service',
            'endpoints': {
                'register': 'POST /auth/register',
                'login': 'POST /auth/login',
                'refresh': 'POST /auth/refresh',
                'logout': 'POST /auth/logout',
                'me': 'GET /auth/me',
                'change_password': 'POST /auth/change-password',
                'health': 'GET /health'
            },
            'documentation': '/docs (coming soon)'
        }), 200
    
    return app


# For running directly with python app.py
if __name__ == '__main__':
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    host = os.getenv('FLASK_RUN_HOST', '127.0.0.1')
    port = int(os.getenv('FLASK_RUN_PORT', '5000'))
    debug = os.getenv('FLASK_DEBUG', 'false').lower() in ('1', 'true', 'yes', 'on')

    app.run(
        host=host,
        port=port,
        debug=debug
    )
