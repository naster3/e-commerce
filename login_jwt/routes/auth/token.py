"""Token lifecycle endpoints (refresh/logout)."""

from datetime import datetime, timezone

from flask import jsonify
from flask_jwt_extended import (
    create_access_token,
    decode_token,
    get_jwt,
    jwt_required,
)

from core.extensions import db
from domain.entities import RefreshToken, RevokedToken, User

from . import auth_bp
from .common import get_current_user_id, get_request_json_dict, token_exp_to_datetime


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token using refresh token."""
    try:
        current_user_id = get_current_user_id()
        jwt_payload = get_jwt()
        refresh_jti = jwt_payload.get("jti")

        user = db.session.get(User, current_user_id)
        if not user or not user.is_active:
            return jsonify({"message": "User not found or inactive"}), 401

        token_record = RefreshToken.query.filter_by(
            jti=refresh_jti,
            user_id=current_user_id,
        ).first()
        if not token_record or not token_record.is_valid:
            return jsonify({"message": "Refresh token revoked or expired"}), 401

        access_token = create_access_token(identity=str(current_user_id))
        return jsonify({"access_token": access_token, "token_type": "Bearer"}), 200

    except Exception as exc:
        return jsonify(
            {"message": "An error occurred during token refresh", "error": str(exc)}
        ), 500


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    """Logout user and revoke access token and optional refresh token."""
    try:
        current_user_id = get_current_user_id()
        current_token_payload = get_jwt()
        data = get_request_json_dict()
        now_utc = datetime.now(timezone.utc)

        access_expires_at = token_exp_to_datetime(current_token_payload)
        RevokedToken.revoke(
            jti=current_token_payload.get("jti"),
            token_type=current_token_payload.get("type", "access"),
            user_id=current_user_id,
            expires_at=access_expires_at,
            reason="logout",
        )

        if "refresh_token" in data:
            try:
                refresh_payload = decode_token(str(data["refresh_token"]))
                refresh_jti = refresh_payload.get("jti")
            except Exception:
                return jsonify({"message": "Invalid refresh token provided"}), 400

            refresh_token = RefreshToken.query.filter_by(
                jti=refresh_jti,
                user_id=current_user_id,
            ).first()

            if refresh_token and not refresh_token.revoked:
                refresh_token.revoked = True
                refresh_token.revoked_at = now_utc

        db.session.commit()
        return jsonify({"message": "Logout successful"}), 200

    except Exception as exc:
        return jsonify({"message": "An error occurred during logout", "error": str(exc)}), 500
