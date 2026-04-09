# login_jwt

Servicio de autenticacion basado en FastAPI para el monorepo.

## Estructura

```text
login_jwt/
|-- api/
|   |-- app.py
|   |-- dependencies.py
|   |-- http.py
|   |-- routers/
|   `-- schemas.py
|-- application/
|   |-- auth_service.py
|   `-- exceptions.py
|-- bootstrap/
|   `-- entrypoint.py
|-- config/
|   `-- settings.py
|-- persistence/
|   |-- db.py
|   `-- models.py
|-- security/
|   |-- dependencies.py
|   |-- state.py
|   `-- tokens.py
|-- app.py
`-- tests/
```

## Entry points

- `login_jwt.app:create_app`

## Rutas

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/me`
- `POST /auth/change-password`
- `GET /health`

## Desarrollo

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest login_jwt/tests tests/unit/test_fastapi_auth_app.py -q
```

`requirements.txt` en esta carpeta ya es autocontenido para este servicio.

## Docker

```bash
docker compose --env-file .env.docker up --build -d
docker compose logs -f
docker compose down
```

## Configuracion

- Configuracion real en `login_jwt/config/settings.py`
- El entorno se resuelve con `APP_ENV` o `ENVIRONMENT`
- `AUTH_AUTO_CREATE_SCHEMA` controla bootstrap de esquema
