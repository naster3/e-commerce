"""Domain schemas (Marshmallow)."""

import re

from marshmallow import Schema, ValidationError, fields, validate, validates

from .entities import User


class UserRegistrationSchema(Schema):
    """Schema for user registration."""

    email = fields.Email(required=True, validate=validate.Length(max=255))
    username = fields.Str(validate=validate.Length(min=3, max=80))
    password = fields.Str(
        required=True, validate=validate.Length(min=8, max=100), load_only=True
    )
    first_name = fields.Str(validate=validate.Length(max=100))
    last_name = fields.Str(validate=validate.Length(max=100))

    @validates("email")
    def validate_email(self, value, **kwargs):
        email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_regex, value):
            raise ValidationError("Invalid email format")

        if User.query.filter_by(email=value.lower()).first():
            raise ValidationError("Email already registered")

    @validates("username")
    def validate_username(self, value, **kwargs):
        if value:
            if not re.match(r"^[a-zA-Z0-9_-]+$", value):
                raise ValidationError(
                    "Username can only contain letters, numbers, hyphens and underscores"
                )

            if User.query.filter_by(username=value).first():
                raise ValidationError("Username already taken")

    @validates("password")
    def validate_password(self, value, **kwargs):
        if len(value) < 8:
            raise ValidationError("Password must be at least 8 characters long")
        if not re.search(r"[A-Z]", value):
            raise ValidationError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", value):
            raise ValidationError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", value):
            raise ValidationError("Password must contain at least one number")


class UserLoginSchema(Schema):
    """Schema for user login."""

    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)


class UserSchema(Schema):
    """Schema for user output."""

    id = fields.Int(dump_only=True)
    email = fields.Email()
    username = fields.Str()
    first_name = fields.Str()
    last_name = fields.Str()
    full_name = fields.Str(dump_only=True)
    is_active = fields.Boolean()
    is_verified = fields.Boolean()
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    last_login = fields.DateTime(dump_only=True)


class TokenSchema(Schema):
    """Schema for JWT tokens."""

    access_token = fields.Str(required=True)
    refresh_token = fields.Str()
    token_type = fields.Str(dump_default="Bearer")
    expires_in = fields.Int()

