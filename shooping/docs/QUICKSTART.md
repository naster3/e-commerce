# Quick Start

Guia rapida para ejecutar `shooping` por separado durante desarrollo.

## 1. Levantar el servicio

```bash
cd shooping
..\.venv\Scripts\python.exe app.py
```

Servicio disponible en [http://127.0.0.1:5000](http://127.0.0.1:5000).

## 2. Verificar salud

```bash
curl http://127.0.0.1:5000/api/v1/health
```

## 3. Variables minimas

```dotenv
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=5000
DATABASE_URL=sqlite:///.runtime/data/cart_service.db
REDIS_URL=redis://localhost:6379/0
SHOPPING_AUTO_CREATE_SCHEMA=true
```

## 4. Opcion Docker standalone

```bash
cd shooping
docker compose up --build -d
```

Levanta:

- API: `http://127.0.0.1:5000`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## 5. Tests

```bash
.\.venv\Scripts\python.exe -m pytest shooping\tests -q
```
