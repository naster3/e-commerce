"""Helpers that tie JWT claims to persisted auth state."""

from __future__ import annotations

from sqlalchemy.orm import Session

from login_jwt.persistence.models import RevokedToken, User

from .tokens import auth_error, token_exp_to_datetime


def ensure_not_revoked(db: Session, payload: dict[str, object]) -> None:
    """Reject tokens whose JTI was explicitly revoked before expiry."""

    jti = payload.get("jti")
    if not jti:
        raise auth_error(401, "Invalid Token", "Invalid token: missing jti")
    revoked = db.query(RevokedToken).filter(RevokedToken.jti == str(jti)).first()
    if revoked is not None:
        raise auth_error(401, "Token Revoked", "The token has been revoked. Please login again.")


def load_user(db: Session, payload: dict[str, object]) -> User:
    """Resolve the JWT subject against the current DB state."""

    user_id = payload.get("sub") or payload.get("user_id")
    try:
        normalized_user_id = int(str(user_id))
    except (TypeError, ValueError):
        raise auth_error(401, "Invalid Token", "Invalid token: invalid user")

    user = db.get(User, normalized_user_id)
    if user is None:
        raise auth_error(404, "NOT_FOUND", "User not found")
    return user


def revoke_access_token(db: Session, payload: dict[str, object], *, reason: str, user_id: int | None) -> None:
    """Persist an access token JTI in the denylist."""

    jti = str(payload.get("jti", ""))
    if not jti:
        return
    existing = db.query(RevokedToken).filter(RevokedToken.jti == jti).first()
    if existing is not None:
        return
    db.add(
        RevokedToken(
            jti=jti,
            token_type=str(payload.get("type", "access")),
            user_id=user_id,
            expires_at=token_exp_to_datetime(payload),
            reason=reason,
        )
    )
