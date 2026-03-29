# Quick Start

Guia rapida para ejecutar `order-service` por separado durante desarrollo.

## 1. Levantar el servicio

```bash
cd order-service
..\\.venv\\Scripts\\python.exe app.py
```

Servicio disponible en [http://127.0.0.1:5002](http://127.0.0.1:5002).

## 2. Migrar la base de datos

```bash
cd order-service
..\\.venv\\Scripts\\python.exe -m alembic upgrade head
```

## 3. Cargar datos de ejemplo

```bash
cd order-service
..\\.venv\\Scripts\\python.exe seed.py
```

## 4. Verificar salud

```bash
curl http://127.0.0.1:5002/api/v1/health
```

## Variables minimas

```dotenv
APP_ENV=development
APP_PORT=5002
DATABASE_URL=sqlite:///order-service/orders_dev.db
JWT_SECRET=dev-secret-key-change-in-production
```

## Problemas comunes

Si el puerto `5002` esta ocupado:

```dotenv
APP_PORT=5003
```

Si quieres correr el flujo completo del producto, usa el gateway del repo en vez de este servicio standalone.
