# Notification Service (Email & SMS)

Microservicio robusto de notificaciones diseñado para e-commerce, con soporte para email y SMS, arquitectura hexagonal, comunicación asíncrona, y observabilidad completa.

## 🏗️ Arquitectura

### Stack Tecnológico

**Backend:**
- Flask 3.0 (Python 3.11+)
- PostgreSQL 16 (persistencia)
- Redis 7 (caché y deduplicación)
- RabbitMQ 3.13 (mensajería asíncrona)
- SQLAlchemy 2.0 (ORM)

**Frontend:**
- React 18
- Vite 5
- Tailwind CSS 3
- React Router 6

**Infraestructura:**
- Docker & Docker Compose
- Prometheus (métricas)
- Grafana (dashboards)
- Jaeger (tracing distribuido)

### Patrones de Diseño

- **Clean/Hexagonal Architecture**: Separación clara entre capas (domain, application, infrastructure, api)
- **Event-Driven**: Comunicación asíncrona via RabbitMQ
- **Strategy Pattern**: Selección de proveedores con fallback
- **Repository Pattern**: Abstracción de persistencia

## 🚀 Inicio Rápido

### Prerrequisitos

- Docker 24+ y Docker Compose 2+
- Make (opcional, para comandos simplificados)

### Instalación

1. **Clonar el repositorio:**
```bash
git clone <repository-url>
cd notification-service
```

2. **Configurar variables de entorno:**
```bash
cp .env.example .env
# Editar .env con tus credenciales
```

3. **Iniciar todos los servicios:**
```bash
make up
# O sin Make:
docker-compose up -d
```

4. **Configurar RabbitMQ (exchanges y queues):**
```bash
make rabbitmq-setup
```

5. **Acceder a los servicios:**
- **Web Panel**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/v1/health
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)

## 📋 Variables de Entorno

Ver `.env.example` para la lista completa. Principales variables:

### Email Providers
```env
EMAIL_PROVIDER=PREFERRED:smtp;FALLBACK:sendgrid
SMTP_HOST=smtp.mailtrap.io
SMTP_PORT=587
SMTP_USER=your-user
SMTP_PASS=your-password
SENDGRID_API_KEY=your-api-key
```

### SMS Providers
```env
SMS_PROVIDER=PREFERRED:twilio;FALLBACK:sns
TWILIO_ACCOUNT_SID=your-sid
TWILIO_AUTH_TOKEN=your-token
TWILIO_PHONE=+18095551234
```

### Webhooks
```env
ALLOWED_WEBHOOK_KEYS=order-service:secret123,payment-service:secret456
```

## 📡 Eventos Soportados

El servicio procesa los siguientes eventos:

- `user.created` - Bienvenida de usuario
- `user.password_reset.requested` - Solicitud de reset de contraseña
- `order.created` - Confirmación de pedido
- `order.paid` - Pedido pagado
- `order.shipped` - Pedido enviado
- `order.delivered` - Pedido entregado
- `order.canceled` - Pedido cancelado
- `payment.failed` - Pago fallido
- `payment.refunded` - Reembolso procesado
- `cart.abandoned` - Recordatorio de carrito abandonado
- `product.back_in_stock` - Producto disponible nuevamente

### Formato de Mensaje

```json
{
  "event_id": "uuid",
  "event_name": "order.paid",
  "occurred_at": "2025-10-28T13:45:00Z",
  "source": "order-service",
  "version": "1.0",
  "data": {
    "user_id": "uuid",
    "email": "user@example.com",
    "phone_e164": "+18095551234",
    "order_id": "ord_123",
    "order_total": 149.90,
    "currency": "USD"
  },
  "meta": {
    "locale": "es-DO",
    "channel_preferences": ["email", "sms"],
    "dedupe_key": "order.paid:ord_123:user_id"
  }
}
```

## 🔌 API Endpoints

### Webhooks

**POST** `/api/v1/webhooks/{source}`
- Recibe eventos de otros servicios
- Requiere header `X-API-Key`

```bash
curl -X POST http://localhost:8000/api/v1/webhooks/order-service \
  -H "Content-Type: application/json" \
  -H "X-API-Key: xyz123" \
  -d @examples/order-paid-event.json
```

### Notificaciones

**GET** `/api/v1/notifications`
- Lista notificaciones con filtros
- Query params: `status`, `channel`, `user_id`, `event_name`, `from`, `to`, `limit`, `offset`

**GET** `/api/v1/notifications/{id}`
- Obtiene detalles de una notificación específica

**POST** `/api/v1/notifications/{id}/retry`
- Reintenta el envío de una notificación fallida

### Test

**POST** `/api/v1/notify/test`
- Envía una notificación de prueba

```bash
curl -X POST http://localhost:8000/api/v1/notify/test \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "subject": "Test",
    "message": "Hello World",
    "channels": ["email"]
  }'
```

### Health

**GET** `/api/v1/health`
- Healthcheck de la API

**GET** `/api/v1/metrics`
- Métricas de Prometheus

## 🔄 Flujo de Trabajo

### 1. Recepción de Evento
- Evento llega via webhook o RabbitMQ
- Se valida el esquema JSON
- Se verifica la clave API (webhooks)

### 2. Deduplicación
- Se calcula hash del `dedupe_key` o `event_id`
- Se verifica en Redis con TTL de 24h
- Si existe, se descarta (idempotencia)

### 3. Creación de Notificación
- Se crea entidad `Notification` en el dominio
- Se persiste en PostgreSQL para auditoría
- Estado inicial: `PENDING`

### 4. Resolución de Preferencias
- Se consultan preferencias del usuario
- Se filtran canales habilitados
- Se verifica quiet hours (horarios de no molestar)

### 5. Rate Limiting
- Se verifica límite de tasa por canal y usuario
- Email: 60/min, SMS: 20/min (configurable)

### 6. Renderizado de Template
- Se busca template por `event_name` + `channel` + `locale`
- Se renderizan variables usando Jinja2
- Fallback a contenido inline si no hay template

### 7. Envío con Fallback
- Se intenta con proveedor preferido
- Si falla, se usa proveedor fallback
- Email: SMTP → SendGrid
- SMS: Twilio → AWS SNS

### 8. Retry con Backoff
- En caso de falla, se reintenta con backoff exponencial
- Delays: 1m, 5m, 15m, 1h, 2h
- Máximo 5 intentos (configurable)

### 9. Dead Letter Queue
- Después de max intentos, va a DLQ
- Requiere intervención manual
- Estado: `DLQ`

## 🧪 Testing

### Backend Tests

```bash
# Run all tests
make test

# With coverage
make test-coverage

# Specific test file
cd backend && pytest tests/unit/test_notification_service.py
```

### Frontend Tests

```bash
make test-frontend
# O:
cd frontend && npm test
```

### Testing Webhooks Manualmente

```bash
# Order paid event
make test-webhook-order

# Payment failed event
make test-webhook-payment
```

## 📊 Observabilidad

### Logs

Logs estructurados en formato JSON:

```bash
# Ver todos los logs
make logs

# Logs de API solamente
make logs-api
```

### Métricas (Prometheus)

Métricas expuestas en `/api/v1/metrics`:
- `notifications_total` - Total de notificaciones
- `notifications_sent` - Notificaciones enviadas exitosamente
- `notifications_failed` - Notificaciones fallidas
- `provider_requests_total` - Requests por proveedor
- `rate_limit_hits` - Hits de rate limiting

Acceder a Prometheus:
```bash
make prometheus-open
# O: http://localhost:9090
```

### Dashboards (Grafana)

Dashboards preconfigurados en Grafana:

1. **Notification Overview** - Métricas generales
2. **Provider Performance** - Rendimiento de proveedores
3. **Error Analysis** - Análisis de errores

Acceder a Grafana:
```bash
make grafana-open
# O: http://localhost:3001 (admin/admin)
```

### Tracing (Jaeger)

Traces distribuidos con OpenTelemetry:
```
http://localhost:16686
```

## 🛠️ Comandos Make

```bash
make help              # Ver todos los comandos disponibles
make build             # Construir imágenes Docker
make up                # Iniciar servicios
make down              # Detener servicios
make restart           # Reiniciar servicios
make logs              # Ver logs
make test              # Ejecutar tests backend
make clean             # Limpiar todo (contenedores, volúmenes, imágenes)
make shell-api         # Shell en contenedor API
make shell-db          # Shell PostgreSQL
make shell-redis       # Redis CLI
make health            # Verificar salud de servicios
make rabbitmq-setup    # Configurar RabbitMQ
```

## 🔐 Seguridad

- ✅ JWT validation para autenticación
- ✅ API keys para webhooks entrantes
- ✅ Rate limiting por usuario y canal
- ✅ CORS configurado correctamente
- ✅ Secrets via variables de entorno
- ✅ No hay credenciales en el código
- ✅ HTTPS recomendado en producción

## 🌐 Internacionalización (i18n)

Soporta locales:
- `es-DO` - Español (República Dominicana)
- `es-ES` - Español (España)
- `en-US` - Inglés (Estados Unidos)
- `en` - Inglés (genérico)

Templates específicos por locale:
```
templates/
  email/
    order.paid.es-DO.html
    order.paid.en.html
  sms/
    order.paid.es-DO.txt
    order.paid.en.txt
```

## 📦 Estructura del Proyecto

```
notification-service/
├── backend/
│   ├── api/v1/                 # API routes
│   ├── application/            # Application services & commands
│   ├── domain/                 # Domain entities & repositories
│   ├── infrastructure/         # DB, MQ, email, SMS, cache
│   ├── config/                 # Configuration
│   ├── templates/              # Jinja2 templates
│   ├── schemas/                # JSON Schemas
│   └── tests/                  # Tests
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── pages/              # Page components
│   │   ├── services/           # API services
│   │   └── utils/              # Utilities
│   └── public/
├── infra/
│   ├── prometheus/             # Prometheus config
│   └── grafana/                # Grafana dashboards
├── docker-compose.yml
├── Makefile
└── README.md
```

## 🚢 Deployment

### Docker Compose (Development)

Ya configurado. Ver sección "Inicio Rápido".

### Kubernetes (Production)

Manifiestos disponibles en `/infra/k8s`:

```bash
kubectl apply -f infra/k8s/
```

Incluye:
- Deployments
- Services
- ConfigMaps
- Secrets
- Ingress
- HorizontalPodAutoscaler

### Variables de Entorno en Producción

Usar Secrets de Kubernetes o servicios como AWS Secrets Manager, HashiCorp Vault.

## 📝 JSON Schemas

Schemas de validación en `/backend/schemas/`:

- `event-base.json` - Schema base de eventos
- `order-paid.json` - Evento order.paid
- `payment-failed.json` - Evento payment.failed
- etc.

## 🤝 Integración con Otros Servicios

### Order Service

```python
# Publicar evento order.paid a RabbitMQ
channel.basic_publish(
    exchange='order.events',
    routing_key='order.paid',
    body=json.dumps(event_data)
)
```

### Payment Service

```bash
# O enviar webhook
curl -X POST https://notifications.example.com/api/v1/webhooks/payment-service \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d @payment-failed-event.json
```

## 🐛 Troubleshooting

### El servicio no inicia

```bash
# Verificar logs
make logs

# Verificar salud de servicios
make health

# Reiniciar
make restart
```

### No se envían emails

1. Verificar configuración SMTP en `.env`
2. Verificar logs: `make logs-api`
3. Probar conexión SMTP manualmente
4. Verificar rate limiting en Redis

### No se envían SMS

1. Verificar credenciales de Twilio/AWS
2. Verificar formato de teléfono (E.164)
3. Verificar saldo/créditos en proveedor

### Base de datos no conecta

```bash
# Verificar si PostgreSQL está running
docker-compose ps db

# Ver logs de base de datos
docker-compose logs db

# Conectar manualmente
make shell-db
```

## 📚 Documentación Adicional

- [API Documentation (OpenAPI)](./docs/openapi.yaml)
- [Architecture Decision Records](./docs/adr/)
- [Database Schema](./docs/database-schema.md)
- [Event Schemas](./backend/schemas/)

## 🔮 Roadmap

- [ ] Push notifications (FCM, APNS)
- [ ] Webhooks salientes (para tracking de eventos)
- [ ] A/B testing de templates
- [ ] Machine learning para optimización de horarios de envío
- [ ] Multi-tenancy
- [ ] Template builder visual en el frontend

## 📄 Licencia

MIT License - ver [LICENSE](LICENSE)

## 👥 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea un branch para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add AmazingFeature'`)
4. Push al branch (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📞 Soporte

Para preguntas o issues, por favor:
- Abre un issue en GitHub
- Contacta al equipo de desarrollo

---

**Made with ❤️ for robust notification systems**
