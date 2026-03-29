# login_jwt

Servicio de autenticacion del monorepo e-commerce. Expone una API FastAPI para registro, login, refresh, logout, perfil y cambio de contrasena.

## Estado actual

- Runtime principal: FastAPI
- Puerto standalone por defecto: `5000`
- Persistencia local por defecto: SQLite dentro de `login_jwt/`
- Integracion en el gateway: `/auth`

## Estructura

```text
login_jwt/
├── app.py
├── fastapi_app.py
├── fastapi/
├── core/
├── domain/
├── docs/
├── postman/
├── tests/
├── docker-compose.yml
├── Dockerfile
├── init-db.sql
└── README.md
```

## Endpoints

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/me`
- `POST /auth/change-password`
- `GET /health`

## Ejecucion local

Este servicio usa el entorno compartido del repo en `/.venv` y el `requirements.txt` raiz.

```bash
cd login_jwt
..\.venv\Scripts\python.exe app.py
```

Servicio disponible en [http://127.0.0.1:5000](http://127.0.0.1:5000).

Variables minimas:

```dotenv
APP_ENV=development
APP_HOST=127.0.0.1
APP_PORT=5000
SECRET_KEY=dev-secret-key-change-me
JWT_SECRET_KEY=dev-jwt-secret-change-me
DATABASE_URL=sqlite:///login_jwt/todo_dev.db
```

## Docker standalone

El compose del servicio levanta la API y PostgreSQL:

```bash
cd login_jwt
docker compose up --build -d
```

## Tests

```bash
.\.venv\Scripts\python.exe -m pytest login_jwt\tests tests\unit\test_fastapi_auth_app.py -q
```

## Notas

- `app.py` es el entrypoint principal del servicio.
- `fastapi_app.py` se mantiene como alias de compatibilidad.
- `docs/MIGRATION_GUIDE.md` ya no es una guia activa de migracion; solo conserva contexto historico.
