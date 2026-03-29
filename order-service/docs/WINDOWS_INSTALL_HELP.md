# Windows Install Help

Notas practicas para levantar `order-service` en Windows cuando hay problemas con PostgreSQL o dependencias binarias.

## Opcion recomendada

El proyecto ya usa `psycopg[binary]`, que evita la mayoria de fallos de `pg_config` en Windows.

```bash
cd C:\Users\manue\OneDrive\Documentos\Code\e-commerce\e-commerce
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Si PostgreSQL no esta disponible

Puedes correr el servicio con SQLite local:

```dotenv
APP_ENV=development
APP_PORT=5002
DATABASE_URL=sqlite:///order-service/orders_dev.db
JWT_SECRET=dev-secret-key-change-in-production
```

Luego:

```bash
cd order-service
..\.venv\Scripts\python.exe app.py
```

Servicio disponible en [http://127.0.0.1:5002](http://127.0.0.1:5002).

## Si quieres usar PostgreSQL local

```dotenv
APP_ENV=development
APP_PORT=5002
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/orders_db
JWT_SECRET=dev-secret-key-change-in-production
```

Aplica migraciones:

```bash
cd order-service
..\.venv\Scripts\python.exe -m alembic upgrade head
```

## Docker

El `Dockerfile` del servicio se construye desde la raiz del monorepo:

```bash
docker build -f order-service/Dockerfile -t order-service .
docker run --rm -p 5002:5002 order-service
```

## Problemas comunes

Si el puerto `5002` esta ocupado:

```dotenv
APP_PORT=5003
```

Si `pip` falla en PowerShell, ejecuta la instalacion usando el Python del entorno virtual:

```bash
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
