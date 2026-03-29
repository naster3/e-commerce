# Arquitectura del Payment Service

## Vista general

`payment-service` es el servicio de pagos del monorepo `e-commerce`. Su runtime HTTP nativo corre sobre FastAPI y se monta en el gateway principal bajo `/payments`.

La ruta canónica del servicio hoy es:

- `payment-service/app/fastapi/` para app, lifecycle, dependencies y routers.
- `payment-service/app/services/` para lógica de negocio.
- `payment-service/app/adapters/` para integración con gateways.
- `payment-service/app/models/` y `payment-service/app/schemas/` para persistencia y contratos.
- `payment-service/app/utils/` para DB, auth, logging y runtime.

## Capas

```text
Cliente HTTP
  -> FastAPI routers
  -> dependencies / auth / idempotency
  -> PaymentService
  -> GatewayFactory
  -> StripeGateway / AzulGateway / MockGateway
  -> SQLAlchemy models + database session
```

## Entrypoints

- [payment-service/app/app.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/app/app.py)
  Entrypoint ASGI de compatibilidad.
- [payment-service/app/fastapi/app.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/app/fastapi/app.py)
  App factory FastAPI real.
- [payment-service/fastapi_app.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/fastapi_app.py)
  Alias de compatibilidad para carga dinámica.
- [payment-service/run.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/run.py)
  Arranque directo del servicio fuera del gateway.

## Routers principales

- [payment-service/app/fastapi/routers/payments.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/app/fastapi/routers/payments.py)
  CRUD y mutaciones de pagos.
- [payment-service/app/fastapi/routers/webhooks.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/app/fastapi/routers/webhooks.py)
  Webhooks de Stripe y Azul con deduplicación.
- [payment-service/app/fastapi/routers/health.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/app/fastapi/routers/health.py)
  Health, readiness y métricas.

## Flujo principal

```text
POST /api/payments/create
  -> validación Pydantic
  -> auth requerida
  -> control de idempotencia
  -> PaymentService.create_payment(...)
  -> selección de gateway
  -> persistencia de Payment / eventos
  -> respuesta JSON
```

## Seguridad

- Autenticación mediante dependencia compartida en [payment-service/app/fastapi/dependencies.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/app/fastapi/dependencies.py).
- Soporte para `Idempotency-Key` en creación y confirmación de pagos.
- Verificación de firma en webhooks.
- Validación de payload con Pydantic.

## Persistencia

- Configuración central en [payment-service/app/config/settings.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/app/config/settings.py).
- Sesiones y tablas en [payment-service/app/utils/database.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/app/utils/database.py).
- Modelos ORM en [payment-service/app/models/payment.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/app/models/payment.py).

## Integraciones externas

- Stripe y Azul se resuelven vía factory en [payment-service/app/adapters/gateway_factory.py](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/payment-service/app/adapters/gateway_factory.py).
- En desarrollo puede activarse `MockGateway`.
- El servicio también puede hablar con auth, orders y notifications a través de URLs configurables.

## Estado actual

La capa FastAPI ya es la ruta principal del servicio. La mayor deuda restante está en documentación auxiliar y tooling standalone, no en el runtime HTTP.
