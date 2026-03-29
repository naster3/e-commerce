# Quick Start

Esta guía cubre el arranque rápido de `payment-service` en el estado actual del monorepo.

## Opción 1: servicio directo

Desde la raíz del repo:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python payment-service\run.py
```

URLs esperadas:

- `http://localhost:5000/health`
- `http://localhost:5000/ready`
- `http://localhost:5000/metrics`
- `http://localhost:5000/docs`

## Opción 2: compose standalone del servicio

Desde `payment-service/`:

```bash
docker compose up --build -d
```

URLs esperadas:

- `http://localhost:5002/health`
- `http://localhost:5002/ready`
- `http://localhost:5002/metrics`
- `http://localhost:5002/docs`

## Variables mínimas

```dotenv
SECRET_KEY=change-this-in-production
JWT_SECRET_KEY=change-this-jwt-secret
STRIPE_SECRET_KEY=
STRIPE_PUBLISHABLE_KEY=
STRIPE_WEBHOOK_SECRET=
AZUL_MERCHANT_ID=
AZUL_AUTH_KEY=
```

Notas:

- En desarrollo el servicio puede correr con SQLite local.
- Para PostgreSQL, define `DATABASE_URL`.
- Si no configuras Stripe o Azul, puedes apoyarte en el mock gateway en desarrollo.

## Prueba rápida

```bash
curl http://localhost:5000/health
```

La respuesta debe indicar `status: healthy`.

## Ejecutar pruebas

Desde la raíz del repo:

```bash
.\.venv\Scripts\python.exe -m pytest tests\unit\test_fastapi_payment_app.py payment-service\tests\test_hardening.py -q
```

## Si usas el gateway del monorepo

Cuando levantas el gateway principal, el servicio cuelga de:

- `http://localhost:5000/payments/health`
- `http://localhost:5000/payments/docs`
- `http://localhost:5000/payments/api/payments/create`
