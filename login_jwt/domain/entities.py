"""Domain entities (SQLAlchemy models)."""

from datetime import datetime, timezone

from core.extensions import bcrypt, db


class TimestampMixin:
    """Mixin for adding created_at and updated_at timestamps."""

    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class User(TimestampMixin, db.Model):
    """User model for authentication and authorization."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))

    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)

    failed_login_attempts = db.Column(db.Integer, default=0, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)
    password_changed_at = db.Column(db.DateTime, nullable=True)

    refresh_tokens = db.relationship(
        "RefreshToken",
        backref="user",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def __init__(
        self, email, password, username=None, first_name=None, last_name=None
    ):
        self.email = email.lower().strip()
        self.username = username
        self.first_name = first_name
        self.last_name = last_name
        self.set_password(password)
        self.password_changed_at = datetime.now(timezone.utc)

    def set_password(self, password):
        if not password or len(password) < 8:
            raise ValueError("Password must be at least 8 characters long")
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")
        self.password_changed_at = datetime.now(timezone.utc)

    def check_password(self, password):
        if not self.is_active:
            return False
        return bcrypt.check_password_hash(self.password_hash, password)

    def update_last_login(self):
        self.last_login = datetime.now(timezone.utc)
        self.failed_login_attempts = 0
        db.session.commit()

    def increment_failed_login(self):
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= 5:
            self.is_active = False
        db.session.commit()

    def reset_failed_login(self):
        self.failed_login_attempts = 0
        db.session.commit()

    @property
    def full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username or self.email

    def to_dict(self, include_email=False):
        data = {
            "id": self.id,
            "username": self.username,
            "full_name": self.full_name,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None,
        }
        if include_email:
            data["email"] = self.email
        return data

    def __repr__(self):
        return f"<User {self.email}>"


class RefreshToken(db.Model):
    """Refresh token model for JWT authentication."""

    __tablename__ = "refresh_tokens"

    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(36), unique=True, nullable=True, index=True)
    token = db.Column(db.String(500), unique=True, nullable=False, index=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    revoked = db.Column(db.Boolean, default=False, nullable=False)
    revoked_at = db.Column(db.DateTime, nullable=True)

    def __init__(self, token, user_id, expires_at, jti=None):
        self.token = token
        self.user_id = user_id
        self.expires_at = expires_at
        self.jti = jti

    @property
    def is_expired(self):
        return datetime.now(timezone.utc) > self.expires_at.replace(tzinfo=timezone.utc)

    @property
    def is_valid(self):
        return not self.is_expired and not self.revoked

    def revoke(self, commit=True):
        self.revoked = True
        self.revoked_at = datetime.now(timezone.utc)
        if commit:
            db.session.commit()

    def __repr__(self):
        return f"<RefreshToken {self.id} for User {self.user_id}>"


class RevokedToken(db.Model):
    """Blocklist for JWT tokens revoked before natural expiration."""

    __tablename__ = "revoked_tokens"

    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(36), unique=True, nullable=False, index=True)
    token_type = db.Column(db.String(20), nullable=False)
    user_id = db.Column(db.Integer, nullable=True, index=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    reason = db.Column(db.String(100), nullable=True)
    revoked_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    def __init__(self, jti, token_type, expires_at, user_id=None, reason=None):
        self.jti = jti
        self.token_type = token_type
        self.expires_at = expires_at
        self.user_id = user_id
        self.reason = reason

    @classmethod
    def is_revoked(cls, jti):
        if not jti:
            return True
        return db.session.query(cls.id).filter_by(jti=jti).first() is not None

    @classmethod
    def revoke(cls, jti, token_type, expires_at, user_id=None, reason=None):
        token = cls.query.filter_by(jti=jti).first()
        if token:
            return token

        token = cls(
            jti=jti,
            token_type=token_type,
            user_id=user_id,
            expires_at=expires_at,
            reason=reason,
        )
        db.session.add(token)
        return token
