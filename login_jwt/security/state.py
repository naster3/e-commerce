"""Helpers que conectan claims JWT con el estado persistido de auth.

Este modulo cubre el punto donde un token ya fue validado criptograficamente,
pero todavia hay que contrastarlo con el estado real guardado en base de datos:
- si el token fue revocado,
- si el usuario sigue existiendo,
- y si el access token actual debe quedar en denylist al cerrar sesion.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from login_jwt.persistence.models import RevokedToken, User

from .tokens import auth_error, token_exp_to_datetime


def ensure_not_revoked(db: Session, payload: dict[str, object]) -> None:
    """Rechazar tokens cuyo JTI ya fue revocado antes de expirar.

    La firma JWT puede seguir siendo valida, pero si el ``jti`` ya esta en la
    denylist el token deja de ser aceptable para el servicio.
    """

    jti = payload.get("jti")
    if not jti:
        raise auth_error(401, "Invalid Token", "Invalid token: missing jti")
    # Revisamos la denylist por identificador unico del token, no por usuario,
    # para poder revocar sesiones concretas sin invalidar todas las demas.
    revoked = db.query(RevokedToken).filter(RevokedToken.jti == str(jti)).first()
    if revoked is not None:
        raise auth_error(401, "Token Revoked", "The token has been revoked. Please login again.")


def load_user(db: Session, payload: dict[str, object]) -> User:
    """Resolver el sujeto del JWT contra el estado actual de la base de datos.

    Aceptamos ``sub`` y ``user_id`` por compatibilidad con tokens emitidos en
    distintas etapas del servicio, pero ambos terminan normalizados al id real
    del usuario persistido.
    """

    user_id = payload.get("sub") or payload.get("user_id")
    try:
        normalized_user_id = int(str(user_id))
    except (TypeError, ValueError):
        raise auth_error(401, "Invalid Token", "Invalid token: invalid user")

    user = db.get(User, normalized_user_id)
    if user is None:
        # El token puede existir pero el usuario ya no, o fue depurado del
        # sistema. En ese caso no seguimos tratando la identidad como valida.
        raise auth_error(404, "NOT_FOUND", "User not found")
    return user


def revoke_access_token(db: Session, payload: dict[str, object], *, reason: str, user_id: int | None) -> None:
    """Guardar el JTI de un access token en la denylist.

    Se usa en logout y en otros flujos donde una sesion ya no debe seguir
    aceptandose aunque el token aun no haya llegado a su expiracion natural.
    """

    jti = str(payload.get("jti", ""))
    if not jti:
        return
    # Si el token ya estaba revocado no repetimos la insercion para evitar
    # ruido y mantener idempotente el cierre de sesion.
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
