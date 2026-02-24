# ðŸš€ GuÃ­a de Inicio RÃ¡pido - Payment Service

> Nota: este repo usa un unico entorno Python compartido en `/.venv` y un unico `requirements.txt` en la raiz.

Esta guÃ­a te ayudarÃ¡ a tener el Payment Service funcionando en menos de 10 minutos.

## âœ… Pre-requisitos

AsegÃºrate de tener instalado:
- [Docker Desktop](https://www.docker.com/products/docker-desktop) (incluye docker-compose)
- Una cuenta de [Stripe](https://stripe.com) (modo test es gratis)
- Editor de cÃ³digo (VS Code recomendado)

## ðŸ“¦ Paso 1: Descargar el Proyecto

```bash
# Descomprimir el archivo del proyecto
unzip payment-service.zip
cd payment-service
```

## ðŸ”‘ Paso 2: Configurar Credenciales

### 2.1 Obtener Claves de Stripe (GRATIS)

1. Visita [Stripe Dashboard](https://dashboard.stripe.com/register)
2. Crea una cuenta (no necesitas tarjeta de crÃ©dito)
3. En el Dashboard, ve a **Developers â†’ API keys**
4. Copia estas claves:
   - **Publishable key** (empieza con `pk_test_...`)
   - **Secret key** (empieza con `sk_test_...`)

### 2.2 Configurar Webhooks de Stripe

1. En Stripe Dashboard, ve a **Developers â†’ Webhooks**
2. Click en **Add endpoint**
3. URL del endpoint: `http://localhost:5000/webhooks/stripe`
4. Selecciona estos eventos:
   - `payment_intent.succeeded`
   - `payment_intent.payment_failed`
   - `charge.refunded`
5. Copia el **Signing secret** (empieza con `whsec_...`)

### 2.3 Crear archivo .env

```bash
# Copiar el archivo de ejemplo
cp backend/.env.example backend/.env

# Editar con tus claves
nano backend/.env
```

**MÃ­nimo requerido para empezar:**

```bash
# Stripe (REQUERIDO)
STRIPE_SECRET_KEY=sk_test_TU_CLAVE_AQUI
STRIPE_PUBLISHABLE_KEY=pk_test_TU_CLAVE_AQUI
STRIPE_WEBHOOK_SECRET=whsec_TU_WEBHOOK_SECRET_AQUI

# Seguridad (generar claves Ãºnicas)
SECRET_KEY=mi-clave-super-secreta-123
JWT_SECRET_KEY=mi-jwt-secreto-456
API_KEY=mi-api-key-789

# Azul (OPCIONAL - puedes dejarlo vacÃ­o por ahora)
AZUL_MERCHANT_ID=
AZUL_AUTH_KEY=
```

**ðŸ’¡ Tip:** Para generar claves seguras:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## ðŸ³ Paso 3: Levantar el Proyecto

### OpciÃ³n A: Con Docker (Recomendado)

```bash
# Iniciar todos los servicios
docker-compose up -d

# Ver los logs en tiempo real
docker-compose logs -f

# Detener cuando termines
docker-compose down
```

### OpciÃ³n B: Desarrollo Local

**Backend:**
```bash
cd backend

# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\\Scripts\\activate

# Instalar dependencias
pip install -r requirements.txt

# Iniciar base de datos con Docker
docker run -d \
  --name payment-postgres \
  -e POSTGRES_DB=payment_service \
  -e POSTGRES_USER=paymentuser \
  -e POSTGRES_PASSWORD=paymentpass \
  -p 5432:5432 \
  postgres:15-alpine

# Ejecutar el servicio
python run.py
```

**Frontend:**
```bash
cd frontend

# Instalar dependencias
npm install

# Crear .env.local
echo "REACT_APP_API_URL=http://localhost:5000" > .env.local
echo "REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_test_TU_CLAVE" >> .env.local

# Iniciar servidor de desarrollo
npm start
```

## ðŸ§ª Paso 4: Probar que Funciona

### 4.1 Verificar Health Checks

```bash
# Backend health check
curl http://localhost:5000/health

# DeberÃ­as ver:
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "..."
}
```

### 4.2 Abrir el Frontend

Visita: http://localhost:3000

DeberÃ­as ver la pÃ¡gina de checkout.

### 4.3 Hacer un Pago de Prueba

1. En el frontend, ingresa:
   - **Nombre:** Test User
   - **Email:** test@example.com
   - **Tarjeta:** `4242 4242 4242 4242`
   - **Fecha:** Cualquier fecha futura (ej: 12/25)
   - **CVC:** 123

2. Click en "Pagar"

3. DeberÃ­as ver un mensaje de Ã©xito âœ…

### 4.4 Verificar en Stripe Dashboard

Ve a [Stripe Dashboard â†’ Payments](https://dashboard.stripe.com/test/payments)

VerÃ¡s tu pago de prueba listado ahÃ­.

## ðŸŽ¯ Paso 5: Hacer tu Primera Llamada a la API

### Crear un Pago con cURL

```bash
curl -X POST http://localhost:5000/api/payments/create \
  -H "Content-Type: application/json" \
  -H "X-API-Key: mi-api-key-789" \
  -d '{
    "user_id": "user_123",
    "order_id": "order_456",
    "amount": 99.99,
    "currency": "USD",
    "gateway": "STRIPE",
    "customer_email": "cliente@example.com",
    "customer_name": "Juan PÃ©rez",
    "description": "Pago de prueba",
    "payment_method_token": "pm_card_visa"
  }'
```

### Con Python

```python
import requests

response = requests.post(
    'http://localhost:5000/api/payments/create',
    headers={
        'Content-Type': 'application/json',
        'X-API-Key': 'mi-api-key-789'
    },
    json={
        'user_id': 'user_123',
        'order_id': 'order_456',
        'amount': 99.99,
        'currency': 'USD',
        'gateway': 'STRIPE',
        'customer_email': 'cliente@example.com',
        'customer_name': 'Juan PÃ©rez',
        'description': 'Pago de prueba',
        'payment_method_token': 'pm_card_visa'
    }
)

print(response.json())
```

### Con JavaScript

```javascript
const response = await fetch('http://localhost:5000/api/payments/create', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-API-Key': 'mi-api-key-789'
  },
  body: JSON.stringify({
    user_id: 'user_123',
    order_id: 'order_456',
    amount: 99.99,
    currency: 'USD',
    gateway: 'STRIPE',
    customer_email: 'cliente@example.com',
    customer_name: 'Juan PÃ©rez',
    description: 'Pago de prueba',
    payment_method_token: 'pm_card_visa'
  })
});

const data = await response.json();
console.log(data);
```

## ðŸ§ª Tarjetas de Prueba de Stripe

Usa estas tarjetas en modo test:

| Tarjeta | NÃºmero | Resultado |
|---------|--------|-----------|
| Visa exitosa | `4242 4242 4242 4242` | âœ… Aprobado |
| Visa rechazada | `4000 0000 0000 0002` | âŒ Rechazado |
| Requiere autenticaciÃ³n | `4000 0025 0000 3155` | ðŸ” 3D Secure |
| Fondos insuficientes | `4000 0000 0000 9995` | âŒ Sin fondos |

**Fecha y CVC:** Cualquier fecha futura y 3 dÃ­gitos.

## ðŸ“Š Ver tus Pagos

### En la Base de Datos

```bash
# Conectarse a PostgreSQL
docker exec -it payment-service-db psql -U paymentuser -d payment_service

# Ver todos los pagos
SELECT id, trace_id, amount, currency, status, gateway FROM payments;

# Salir
\q
```

### En la API

```bash
# Obtener todos los pagos
curl http://localhost:5000/api/payments \
  -H "X-API-Key: mi-api-key-789"

# Obtener un pago especÃ­fico
curl http://localhost:5000/api/payments/{payment_id} \
  -H "X-API-Key: mi-api-key-789"

# Obtener pagos de un usuario
curl http://localhost:5000/api/payments/user/user_123 \
  -H "X-API-Key: mi-api-key-789"
```

## ðŸ”§ Operaciones Avanzadas

### Reembolsar un Pago

```bash
curl -X POST http://localhost:5000/api/payments/refund \
  -H "Content-Type: application/json" \
  -H "X-API-Key: mi-api-key-789" \
  -d '{
    "payment_id": "pay_abc123",
    "amount": 99.99,
    "reason": "requested_by_customer"
  }'
```

### Cancelar un Pago Pendiente

```bash
curl -X POST http://localhost:5000/api/payments/{payment_id}/cancel \
  -H "X-API-Key: mi-api-key-789"
```

## ðŸ› Troubleshooting

### Error: "No se puede conectar a la base de datos"

```bash
# Verificar que PostgreSQL estÃ¡ corriendo
docker ps | grep postgres

# Reiniciar PostgreSQL
docker-compose restart postgres

# Ver logs
docker-compose logs postgres
```

### Error: "Stripe API key invÃ¡lida"

- Verifica que copiaste correctamente la clave
- AsegÃºrate de usar la clave de **test** (empieza con `sk_test_`)
- La clave debe estar en el archivo `.env` sin espacios

### Error: "CORS policy"

AsegÃºrate de que `CORS_ORIGINS` en el `.env` incluye `http://localhost:3000`

### El frontend no carga

```bash
# Verificar que el backend estÃ¡ corriendo
curl http://localhost:5000/health

# Verificar logs del frontend
docker-compose logs payment-frontend
```

## ðŸ“š PrÃ³ximos Pasos

### 1. Explorar el CÃ³digo

```
backend/
â”œâ”€â”€ app/
â”‚   â”œâ”€â”€ routes/          # ðŸ‘ˆ Empieza aquÃ­ - Endpoints
â”‚   â”œâ”€â”€ services/        # LÃ³gica de negocio
â”‚   â”œâ”€â”€ adapters/        # Gateways de pago
â”‚   â””â”€â”€ models/          # Modelos de datos
```

### 2. Configurar Azul (Opcional)

Si estÃ¡s en RepÃºblica Dominicana, puedes integrar Azul:

```bash
# Editar .env
AZUL_MERCHANT_ID=tu_merchant_id
AZUL_AUTH_KEY=tu_auth_key
```

Reiniciar el servicio y ya podrÃ¡s usar `"gateway": "AZUL"` en tus requests.

### 3. Agregar Tests

```bash
cd backend
pytest tests/
```

### 4. Ver MÃ©tricas

Visita http://localhost:5000/metrics para ver mÃ©tricas Prometheus.

### 5. Leer la DocumentaciÃ³n Completa

- [README.md](README.md) - DocumentaciÃ³n general
- [ARQUITECTURA.md](ARQUITECTURA.md) - Detalles de arquitectura
- [backend/README.md](backend/README.md) - DocumentaciÃ³n del backend

## ðŸ’¡ Tips Ãštiles

### Logs Estructurados

```bash
# Ver logs en tiempo real
docker-compose logs -f payment-service

# Filtrar por nivel
docker-compose logs payment-service | grep ERROR
```

### Reiniciar Limpio

```bash
# Detener y eliminar todo (incluyendo volÃºmenes)
docker-compose down -v

# Volver a levantar
docker-compose up -d
```

### Modo Debug

En `.env`:
```bash
DEBUG=True
LOG_LEVEL=DEBUG
```

Reiniciar:
```bash
docker-compose restart payment-service
```

## ðŸ†˜ Â¿Necesitas Ayuda?

- ðŸ“– Lee el [README.md](README.md) completo
- ðŸ—ï¸ Revisa [ARQUITECTURA.md](ARQUITECTURA.md)
- ðŸ› Abre un issue en GitHub
- ðŸ’¬ Contacta al equipo de soporte

## âœ… Checklist de VerificaciÃ³n

DespuÃ©s de seguir esta guÃ­a, deberÃ­as tener:

- [ ] Docker corriendo con 3 contenedores (postgres, payment-service, payment-frontend)
- [ ] Backend respondiendo en http://localhost:5000/health
- [ ] Frontend cargando en http://localhost:3000
- [ ] Credenciales de Stripe configuradas
- [ ] Pago de prueba exitoso con tarjeta 4242...
- [ ] Pago visible en Stripe Dashboard
- [ ] API respondiendo correctamente a requests

Â¡Felicidades! ðŸŽ‰ Tienes tu Payment Service funcionando. Ahora puedes empezar a integrar con tus otros servicios.


