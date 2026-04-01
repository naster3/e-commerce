# login_jwt

Servicio de autenticacion del monorepo e-commerce. Expone una API FastAPI para registro, login, refresh, logout, perfil y cambio de contrasena.

## Estado actual

- Runtime principal: FastAPI
- Puerto standalone por defecto: `5000`
- Persistencia local por defecto: SQLite dentro de `login_jwt/`
- Integracion en el gateway: `/auth`
- Alias legacy conservados: `app.py`, `fastapi_app.py`, `config.py`

## Estructura

La estructura se reorganizo para separar mejor:

- `entrypoints/`: arranque, wrappers y compatibilidad
- `fastapi/api/`: composicion HTTP y routers
- `fastapi/`: infraestructura auth compartida (DB, security, services, schemas)

```text
login_jwt/
|-- app.py                     # wrapper legacy -> entrypoints.app
|-- fastapi_app.py             # wrapper legacy -> entrypoints.fastapi_app
|-- config.py                  # wrapper legacy -> entrypoints.config
|-- entrypoints/
|   |-- app.py
|   |-- config.py
|   `-- fastapi_app.py
|-- core/
|-- fastapi/
|   |-- api/
|   |   |-- app.py
|   |   `-- routers/
|   |-- app.py                 # wrapper legacy -> fastapi.api.app
|   `-- routers/               # wrappers legacy -> fastapi.api.routers
|-- docs/
|-- migrations/
|-- postman/
|-- tests/
|-- Dockerfile
`-- README.md
```

## Endpoints standalone

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/me`
- `POST /auth/change-password`
- `GET /health`

Dentro del gateway se monta con prefijo vacio y queda expuesto bajo `/auth/*`.

## Contrato de tokens

- `POST /auth/login` devuelve `access_token` y `refresh_token`.
- `POST /auth/refresh` rota el refresh token en cada uso. El cliente debe persistir ambos tokens nuevos.
- `POST /auth/logout` debe recibir el `refresh_token` actual si el cliente quiere invalidar tambien la sesion larga.
- Los refresh tokens se guardan hashados y los access tokens revocados se persisten por `jti`.
- La limpieza de tokens expirados se ejecuta de forma oportunista durante flujos de autenticacion.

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
DATABASE_URL=sqlite:///todo_dev.db
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

## Docker standalone

El compose del servicio levanta la API y PostgreSQL:

```bash
cd login_jwt
docker compose --env-file .env.docker up --build -d
```

## Tests

```bash
.\.venv\Scripts\python.exe -m pytest login_jwt\tests tests\unit\test_fastapi_auth_app.py -q
```

## Notas

- `app.py` es el entrypoint principal del servicio.
- `fastapi_app.py` se mantiene como alias de compatibilidad.
- `config.py` redirige a `core.config` para imports antiguos.
- `docs/MIGRATION_GUIDE.md` solo conserva contexto historico.
