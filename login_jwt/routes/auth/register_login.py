"""Registration and login endpoints."""

from typing import Any

from marshmallow import ValidationError
from flask import jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, decode_token

from core.extensions import db
from domain.entities import RefreshToken, User

from . import auth_bp
from .common import (
    get_request_json_dict,
    token_exp_to_datetime,
    user_login_schema,
    user_registration_schema,
    user_schema,
)


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user."""
    try:
        data = get_request_json_dict()
        if not data:
            return jsonify({"message": "No data provided"}), 400

        loaded_data = user_registration_schema.load(data)
        if not isinstance(loaded_data, dict):
            return jsonify({"message": "Validation error", "errors": {"body": ["Invalid payload"]}}), 400
        validated_data: dict[str, Any] = loaded_data

        new_user = User(
            email=validated_data["email"],
            password=validated_data["password"],
            username=validated_data.get("username"),
            first_name=validated_data.get("first_name"),
            last_name=validated_data.get("last_name"),
        )

        db.session.add(new_user)
        db.session.commit()

        return jsonify(
            {
                "message": "User registered successfully",
                "user": user_schema.dump(new_user),
            }
        ), 201

    except ValidationError as err:
        return jsonify({"message": "Validation error", "errors": err.messages}), 400
    except Exception as exc:
        db.session.rollback()
        return jsonify(
            {"message": "An error occurred during registration", "error": str(exc)}
        ), 500


@auth_bp.route("/login", methods=["POST"])
def login():
    """Authenticate user and return JWT tokens."""
    try:
        data = get_request_json_dict()
        if not data:
            return jsonify({"message": "No data provided"}), 400

        loaded_data = user_login_schema.load(data)
        if not isinstance(loaded_data, dict):
            return jsonify({"message": "Validation error", "errors": {"body": ["Invalid payload"]}}), 400
        validated_data: dict[str, Any] = loaded_data
        user = User.query.filter_by(email=validated_data["email"].lower()).first()

        if not user:
            return jsonify({"message": "Invalid email or password"}), 401

        if not user.is_active:
            return jsonify(
                {
                    "message": (
                        "Account is locked due to multiple failed login attempts. "
                        "Please contact support."
                    )
                }
            ), 403

        if not user.check_password(validated_data["password"]):
            user.increment_failed_login()
            remaining_attempts = 5 - user.failed_login_attempts

            if remaining_attempts > 0:
                return jsonify(
                    {
                        "message": "Invalid email or password",
                        "remaining_attempts": remaining_attempts,
                    }
                ), 401

            return jsonify(
                {"message": "Account locked due to too many failed login attempts"}
            ), 403

        user.reset_failed_login()
        user.update_last_login()

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        refresh_payload = decode_token(refresh_token)
        refresh_expires_at = token_exp_to_datetime(refresh_payload)

        refresh_token_obj = RefreshToken(
            token=refresh_token,
            user_id=user.id,
            expires_at=refresh_expires_at,
            jti=refresh_payload.get("jti"),
        )
        db.session.add(refresh_token_obj)
        db.session.commit()

        return jsonify(
            {
                "message": "Login successful",
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "Bearer",
                "user": user_schema.dump(user),
            }
        ), 200

    except ValidationError as err:
        return jsonify({"message": "Validation error", "errors": err.messages}), 400
    except Exception as exc:
        db.session.rollback()
        return jsonify({"message": "An error occurred during login", "error": str(exc)}), 500
