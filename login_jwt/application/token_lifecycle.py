"""Utilidades internas para mantener el estado de tokens persistidos."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from login_jwt.persistence.models import RefreshToken, RevokedToken, User
from login_jwt.security import TokenManager, hash_refresh_token


def cleanup_expired_tokens(db: Session) -> None:
    """Elimina filas que ya no influyen en decisiones de autenticacion."""

    now_utc = datetime.now(UTC)
    (
        db.query(RefreshToken)
        .filter(
            (RefreshToken.expires_at < now_utc)
            | ((RefreshToken.revoked.is_(True)) & (RefreshToken.revoked_at < now_utc))
        )
        .delete(synchronize_session=False)
    )
    (
        db.query(RevokedToken)
        .filter(RevokedToken.expires_at < now_utc)
        .delete(synchronize_session=False)
    )


def issue_refresh_token(db: Session, token_manager: TokenManager, user: User) -> str:
    """Crea y persiste un refresh token hasheado.

    El token en texto plano solo vive lo necesario para devolverse al cliente;
    en base de datos se almacena su hash.
    """

    refresh_token = token_manager.create_refresh_token(user)
    refresh_payload = token_manager.decode_token(refresh_token)
    db.add(
        RefreshToken(
            token=hash_refresh_token(refresh_token),
            user_id=user.id,
            expires_at=datetime.fromtimestamp(int(refresh_payload["exp"]), tz=UTC),
            jti=str(refresh_payload.get("jti", "")),
        )
    )
    return refresh_token
