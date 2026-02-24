# login_jwt

Authentication microservice built with Flask, JWT, SQLAlchemy, and Marshmallow.

This service currently exposes authentication APIs only. Task CRUD endpoints are not part of this module.

## Features

- User registration and login
- Access and refresh JWT tokens
- Refresh token persistence in database
- Token revocation with blocklist (`revoked_tokens`)
- Account lock after repeated failed login attempts
- Password change with session invalidation
- Global API error handlers

## Project Layout

```text
login_jwt/
  app.py                        # Flask app factory entrypoint
  core/
    config.py                   # Environment and settings
    extensions.py               # Flask extensions + JWT callbacks
  domain/
    entities.py                 # SQLAlchemy models
    schemas.py                  # Marshmallow schemas
    models.py                   # compatibility re-export
  routes/
    auth/
      __init__.py               # auth blueprint
      common.py                 # shared helpers/schemas
      register_login.py         # register/login endpoints
      token.py                  # refresh/logout endpoints
      profile.py                # me/change-password endpoints
  utils/
    decorators.py
    error_handlers.py
    helpers.py

  # Backward-compatible wrappers for legacy imports
  config.py
  extensions.py
  models.py
```

## Endpoints

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh` (requires refresh token in `Authorization: Bearer ...`)
- `POST /auth/logout` (requires access token; optional `refresh_token` in body to revoke it)
- `GET /auth/me` (requires access token)
- `POST /auth/change-password` (requires access token)
- `GET /health`

## Token Revocation Behavior

- Access tokens:
  - On `POST /auth/logout`, current access token JTI is inserted into `revoked_tokens`.
  - On `POST /auth/change-password`, current access token is also revoked.
- Refresh tokens:
  - Created on login and persisted in `refresh_tokens` with JTI and expiration.
  - `POST /auth/refresh` validates that refresh token exists in DB and is not revoked/expired.
  - On password change, all active refresh tokens for the user are revoked.
  - Optional refresh token revocation can be done during logout by sending it in request body.

JWT callbacks in `extensions.py` enforce blocklist checks for protected routes.

## Local Run

From repo root (shared monorepo environment):

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Run service:

```bash
cd login_jwt
python app.py
```

Service default URL: `http://localhost:5000`

## Environment

Copy `login_jwt/.env.example` to `login_jwt/.env` and configure at least:

- `FLASK_ENV`
- `SECRET_KEY`
- `JWT_SECRET_KEY`
- `DATABASE_URL`

Never keep example secrets in production.
