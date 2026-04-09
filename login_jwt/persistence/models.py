"""Modelos SQLAlchemy del estado de autenticación.

Aquí se persiste la parte sensible del servicio:
- usuarios,
- refresh tokens activos o revocados,
- access tokens revocados por `jti`.

La idea es que la base de datos sea la fuente de verdad para el ciclo de vida
de la sesión, incluso cuando el JWT por sí solo parezca válido.
"""

from __future__ import annotations

from datetime import datetime, timezone

import bcrypt
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base declarativa compartida por todas las tablas del servicio auth."""


class TimestampMixin:
    """Campos de auditoría básicos para entidades mutables.

    Se usa en tablas donde conviene saber cuándo nació el registro y cuándo fue
    la última actualización persistida.
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class User(TimestampMixin, Base):
    """Usuario autenticable del sistema.

    Esta entidad guarda:
    - identidad básica,
    - estado de activación/verificación,
    - métricas simples de seguridad como intentos fallidos,
    - y el hash de contraseña, nunca la contraseña en texto plano.
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    username: Mapped[str | None] = mapped_column(String(80), unique=True, nullable=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    first_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    last_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    failed_login_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    password_changed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    refresh_tokens = relationship(
        "RefreshToken",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def set_password(self, password: str, *, rounds: int = 12) -> None:
        """Genera y guarda un nuevo hash bcrypt.

        `rounds` permite que la política de costo venga desde configuración sin
        acoplar el modelo a una constante fija. Cada cambio actualiza también
        `password_changed_at`, que sirve luego para auditoría y revocación.
        """

        if not password or len(password) < 8:
            raise ValueError("Password must be at least 8 characters long")
        normalized_rounds = max(4, int(rounds))
        # Nunca se guarda la contraseña original. Solo el hash bcrypt resultante.
        self.password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt(rounds=normalized_rounds),
        ).decode("utf-8")
        self.password_changed_at = datetime.now(timezone.utc)

    def check_password(self, password: str) -> bool:
        """Compara una contraseña candidata con el hash persistido.

        Si el usuario ya está inactivo devolvemos `False` inmediatamente para no
        tratar una cuenta bloqueada como autenticable.
        """

        if not self.is_active:
            return False
        return bcrypt.checkpw(password.encode("utf-8"), self.password_hash.encode("utf-8"))

    def full_name(self) -> str:
        """Devuelve el mejor nombre visible disponible para la UI."""

        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username or self.email

    def to_dict(self) -> dict[str, object]:
        """Serializa una vista segura del usuario para respuestas HTTP.

        Aquí solo salen campos de perfil; nunca el hash ni metadatos internos de
        seguridad.
        """

        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name(),
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None,
        }


class RefreshToken(Base):
    """Refresh token persistido en base de datos.

    Aunque el token se firma como JWT, se registra además en la base de datos
    para poder:
    - rotarlo como token de un solo uso,
    - revocarlo explícitamente,
    - y rechazar un refresh reusado aunque su firma siga siendo válida.
    """

    __tablename__ = "refresh_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    jti: Mapped[str | None] = mapped_column(String(36), unique=True, nullable=True, index=True)
    token: Mapped[str] = mapped_column(String(500), unique=True, nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    revoked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="refresh_tokens")

    @property
    def is_expired(self) -> bool:
        """Indica si el refresh token ya venció según su fecha persistida."""

        return datetime.now(timezone.utc) > self.expires_at.replace(tzinfo=timezone.utc)

    @property
    def is_valid(self) -> bool:
        """Resume la validez operativa del refresh token.

        Un token deja de ser usable si expiró o si ya fue revocado por logout,
        rotación o cambio de contraseña.
        """

        return not self.is_expired and not self.revoked


class RevokedToken(Base):
    """Denylist de JWT ya invalidados.

    Se usa sobre todo para access tokens, donde no basta con esperar al `exp`
    cuando el usuario hace logout o cambia su contraseña. Persistir el `jti`
    permite cortar la sesión antes de que el token expire por tiempo.
    """

    __tablename__ = "revoked_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    jti: Mapped[str] = mapped_column(String(36), unique=True, nullable=False, index=True)
    token_type: Mapped[str] = mapped_column(String(20), nullable=False)
    user_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    reason: Mapped[str | None] = mapped_column(String(100), nullable=True)
    revoked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
