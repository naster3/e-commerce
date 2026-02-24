"""
Flask extensions initialization.
Extensions are initialized here and then imported into app.py
"""

from flask import jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_marshmallow import Marshmallow

# Initialize extensions
db = SQLAlchemy()
bcrypt = Bcrypt()
jwt = JWTManager()
cors = CORS()
ma = Marshmallow()


def init_extensions(app):
    """
    Initialize Flask extensions with the app instance.
    
    Args:
        app: Flask application instance
    """
    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={
        r"/*": {
            "origins": ["http://localhost:5173", "http://localhost:3000"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    ma.init_app(app)
    _register_jwt_callbacks()


def _register_jwt_callbacks():
    """Register JWT lifecycle callbacks (blocklist, error responses)."""

    @jwt.token_in_blocklist_loader
    def is_token_revoked(jwt_header, jwt_payload):
        # Local import avoids circular import at module load time.
        from domain.entities import RefreshToken, RevokedToken

        jti = jwt_payload.get("jti")
        token_type = jwt_payload.get("type")

        if RevokedToken.is_revoked(jti):
            return True

        if token_type == "refresh":
            token_record = RefreshToken.query.filter_by(jti=jti).first()
            if not token_record:
                return True
            return not token_record.is_valid

        return False

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "error": "Token Revoked",
            "message": "The token has been revoked. Please login again."
        }), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "error": "Token Expired",
            "message": "The authentication token has expired. Please login again."
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({
            "error": "Invalid Token",
            "message": f"Invalid token: {reason}"
        }), 401

    @jwt.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({
            "error": "Missing Authorization Header",
            "message": reason
        }), 401
