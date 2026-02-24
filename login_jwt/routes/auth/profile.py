"""Authenticated user profile endpoints."""

from datetime import datetime, timezone

from flask import jsonify
from flask_jwt_extended import get_jwt, jwt_required

from core.extensions import db
from domain.entities import RefreshToken, RevokedToken, User

from . import auth_bp
from .common import (
    get_current_user_id,
    get_request_json_dict,
    token_exp_to_datetime,
    user_schema,
)


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():
    """Get current authenticated user information."""
    try:
        current_user_id = get_current_user_id()
        user = db.session.get(User, current_user_id)

        if not user:
            return jsonify({"message": "User not found"}), 404

        return jsonify({"user": user_schema.dump(user)}), 200

    except Exception as exc:
        return jsonify({"message": "An error occurred", "error": str(exc)}), 500


@auth_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_password():
    """Change current user password and revoke active sessions."""
    try:
        current_user_id = get_current_user_id()
        user = db.session.get(User, current_user_id)

        if not user:
            return jsonify({"message": "User not found"}), 404

        data = get_request_json_dict()
        if not data or "current_password" not in data or "new_password" not in data:
            return jsonify({"message": "Current and new password required"}), 400

        if not user.check_password(data["current_password"]):
            return jsonify({"message": "Current password is incorrect"}), 401

        if len(data["new_password"]) < 8:
            return jsonify({"message": "New password must be at least 8 characters"}), 400

        user.set_password(data["new_password"])

        now_utc = datetime.now(timezone.utc)
        RefreshToken.query.filter_by(user_id=user.id, revoked=False).update(
            {
                "revoked": True,
                "revoked_at": now_utc,
            }
        )

        current_token_payload = get_jwt()
        access_expires_at = token_exp_to_datetime(current_token_payload)
        RevokedToken.revoke(
            jti=current_token_payload.get("jti"),
            token_type=current_token_payload.get("type", "access"),
            user_id=current_user_id,
            expires_at=access_expires_at,
            reason="password_changed",
        )

        db.session.commit()
        return jsonify({"message": "Password changed successfully"}), 200

    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        return jsonify({"message": "An error occurred", "error": str(exc)}), 500
