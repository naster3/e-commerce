# Order Service - E-commerce Order Management System

> Nota: este repo usa un unico entorno Python compartido en `/.venv` y un unico `requirements.txt` en la raiz.

Sistema completo de gestiÃ³n de Ã³rdenes para e-commerce con arquitectura hexagonal/clean, backend en Flask y frontend en React + Vite + Tailwind.

## ðŸ—ï¸ Arquitectura

### Backend (Flask)
- **Arquitectura Hexagonal/Clean Architecture** con DDD (Domain-Driven Design)
- **Capas:**
  - **Dominio**: Entidades, Value Objects, Eventos, Reglas de negocio
  - **AplicaciÃ³n**: Casos de uso, DTOs, Servicios
  - **Infraestructura**: Repositorios, Outbox, Providers (Payment/Shipping)
  - **API**: REST endpoints, validaciÃ³n, manejo de errores

### Frontend (React + Vite)
- **React 18** con hooks
- **Vite** para build y dev server
- **Tailwind CSS** para estilos
- **Zustand** para gestiÃ³n de estado (elegido por simplicidad y performance)
- **TanStack Query** para data fetching y cachÃ©
- **React Router** para navegaciÃ³n

## âœ¨ CaracterÃ­sticas

### Funcionales
- âœ… Crear Ã³rdenes desde checkout
- âœ… Estados de orden: `CREATED`, `PENDING_PAYMENT`, `PAID`, `FULFILLMENT_IN_PROGRESS`, `SHIPPED`, `DELIVERED`, `CANCELLED`
- âœ… **Idempotencia** en creaciÃ³n y acciones de Ã³rdenes
- âœ… IntegraciÃ³n con proveedores de pago y envÃ­o (mockeables)
- âœ… **PatrÃ³n Outbox** para eventos de dominio
- âœ… Timeline de eventos por orden
- âœ… Filtros y paginaciÃ³n

### TÃ©cnicas
- âœ… Domain Events: `OrderPlaced`, `OrderPaid`, `OrderShipped`, `OrderCancelled`
- âœ… Strategy Pattern para providers
- âœ… Repository Pattern
- âœ… Unit of Work Pattern
- âœ… ValidaciÃ³n con Pydantic
- âœ… Migraciones con Alembic
- âœ… Tests con pytest
- âœ… CORS configurado
- âœ… Responsive design

## ðŸ“‹ Requisitos Previos

- Python 3.10+
- Node.js 18+
- PostgreSQL 15+
- pip y npm

## ðŸš€ InstalaciÃ³n y EjecuciÃ³n

### 1. Clonar o descargar el proyecto

```bash
cd order-service
```

### 2. Backend Setup

```bash
cd backend

# Crear entorno virtual
python -m venv .venv

# Activar entorno virtual
# En Windows:
.venv\Scripts\activate
# En Linux/Mac:
source .venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Copiar .env de ejemplo
cp .env.example .env

# Editar .env con tus credenciales de PostgreSQL si es necesario
```

### 3. Base de Datos

**OpciÃ³n A: Docker (Recomendado)**
```bash
# Desde la raÃ­z del proyecto
docker-compose up -d

# Esperar a que PostgreSQL estÃ© listo
```

**OpciÃ³n B: PostgreSQL Local**
```bash
# Crear base de datos
createdb orders_db

# O con psql:
psql -U postgres
CREATE DATABASE orders_db;
\q
```

### 4. Ejecutar Migraciones

```bash
cd backend
alembic upgrade head
```

### 5. (Opcional) Seed de Datos

```bash
python seed.py
```

Esto crearÃ¡ 3 Ã³rdenes de ejemplo en diferentes estados.

### 6. Ejecutar Backend

```bash
# Modo desarrollo
python app.py

# O con gunicorn (producciÃ³n)
gunicorn wsgi:app
```

El backend estarÃ¡ disponible en: `http://localhost:5000`

### 7. Frontend Setup

```bash
cd frontend

# Instalar dependencias
npm install

# Copiar .env de ejemplo
cp .env.example .env

# El archivo .env ya tiene la URL correcta por defecto:
# VITE_API_BASE_URL=http://localhost:5000/api/v1
```

### 8. Ejecutar Frontend

```bash
npm run dev
```

El frontend estarÃ¡ disponible en: `http://localhost:5173`

## ðŸ“š API Endpoints

### Health Check
```
GET /api/v1/health
```

### Ã“rdenes

**Crear Orden**
```
POST /api/v1/orders
Headers: Idempotency-Key: <uuid>
Body: {
  "customer": {
    "name": "John Doe",
    "email": "john@example.com"
  },
  "items": [
    {
      "sku": "SKU-001",
      "name": "Product",
      "quantity": 2,
      "unitPrice": 29.99
    }
  ],
  "shippingAddress": { ... },
  "billingAddress": { ... },
  "paymentMethod": "credit_card"
}
```

**Listar Ã“rdenes**
```
GET /api/v1/orders?status=PAID&page=1&page_size=20
```

**Obtener Orden**
```
GET /api/v1/orders/:orderId
```

**Pagar Orden**
```
POST /api/v1/orders/:orderId/pay
Headers: Idempotency-Key: <uuid>
```

**Enviar Orden**
```
POST /api/v1/orders/:orderId/ship
Body: { "carrier": "FedEx" }
```

**Cancelar Orden**
```
POST /api/v1/orders/:orderId/cancel
Body: { "reason": "Cliente cambiÃ³ de opiniÃ³n" }
```

**Timeline de Orden**
```
GET /api/v1/orders/:orderId/timeline
```

## ðŸ§ª Tests

```bash
cd backend
pytest
```

Tests incluidos:
- âœ… Tests de dominio (entidades, value objects, reglas de negocio)
- âœ… Tests de transiciones de estado
- âœ… Tests de operaciones con Money

## ðŸ“¦ Estructura del Proyecto

```
order-service/
â”œâ”€â”€ backend/
â”‚   â”œâ”€â”€ domain/           # Entidades, Value Objects, Eventos
â”‚   â”œâ”€â”€ application/      # Casos de uso, DTOs, Servicios
â”‚   â”œâ”€â”€ infrastructure/   # Repos, DB, Providers
â”‚   â”œâ”€â”€ api/              # REST endpoints
â”‚   â”œâ”€â”€ tests/            # Tests
â”‚   â”œâ”€â”€ alembic/          # Migraciones
â”‚   â”œâ”€â”€ app.py            # Flask app
â”‚   â”œâ”€â”€ config.py         # ConfiguraciÃ³n
â”‚   â”œâ”€â”€ requirements.txt
â”‚   â””â”€â”€ seed.py           # Datos de ejemplo
â”‚
â”œâ”€â”€ frontend/
â”‚   â”œâ”€â”€ src/
â”‚   â”‚   â”œâ”€â”€ api/          # Cliente HTTP, funciones API
â”‚   â”‚   â”œâ”€â”€ store/        # Zustand store
â”‚   â”‚   â”œâ”€â”€ pages/        # PÃ¡ginas (Orders, Detail, Checkout)
â”‚   â”‚   â”œâ”€â”€ components/   # Componentes de orden
â”‚   â”‚   â”œâ”€â”€ ui/           # Componentes UI reutilizables
â”‚   â”‚   â”œâ”€â”€ App.jsx       # Router principal
â”‚   â”‚   â””â”€â”€ main.jsx      # Entry point
â”‚   â”œâ”€â”€ package.json
â”‚   â””â”€â”€ vite.config.js
â”‚
â””â”€â”€ docker-compose.yml    # PostgreSQL
```

## ðŸŽ¯ Flujo de Uso TÃ­pico

1. **Abrir el frontend**: `http://localhost:5173`
2. **Ver Ã³rdenes existentes**: PÃ¡gina principal lista todas las Ã³rdenes
3. **Filtrar**: Por estado o email de cliente
4. **Ver detalle**: Click en cualquier orden
5. **Crear nueva orden**: 
   - Click en "Nueva Orden"
   - Llenar formulario
   - Click en "Crear Orden"
6. **Acciones sobre orden**:
   - Si estÃ¡ en `PENDING_PAYMENT`: Procesar Pago
   - Si estÃ¡ en `PAID`: Enviar Orden
   - Si no estÃ¡ enviada: Cancelar
7. **Ver timeline**: Tab "Timeline" muestra historial de eventos

## ðŸ”’ Idempotencia

Todos los endpoints de escritura usan **Idempotency-Key** para garantizar que requests duplicados no creen recursos duplicados. El frontend genera automÃ¡ticamente UUIDs Ãºnicos por cada operaciÃ³n.

## ðŸŒ CORS

El backend estÃ¡ configurado para aceptar requests desde:
- `http://localhost:5173` (dev)
- `http://localhost:3000` (alternativo)

Puedes modificar esto en `.env`:
```
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

## ðŸ› ï¸ TecnologÃ­as Utilizadas

### Backend
- Flask 3.0
- SQLAlchemy 2.0
- Alembic
- Pydantic
- PostgreSQL
- pytest

### Frontend
- React 18
- Vite 5
- Tailwind CSS 3
- Zustand
- TanStack Query (React Query)
- React Router 6
- date-fns

## ðŸ“ Decisiones de DiseÃ±o

### Â¿Por quÃ© Zustand en lugar de Redux?
- **Menos boilerplate**: No requiere actions, reducers, ni providers
- **Mejor DX**: API simple e intuitiva
- **Performance**: Actualizaciones granulares sin re-renders innecesarios
- **Bundle size**: MÃ¡s liviano que Redux Toolkit

### Â¿Por quÃ© TanStack Query?
- **CachÃ© automÃ¡tico**: Evita requests innecesarios
- **InvalidaciÃ³n inteligente**: Refresca datos cuando es necesario
- **Estados de carga/error**: Manejo declarativo
- **Retries automÃ¡ticos**: Resilencia ante fallos de red

## ðŸš€ Mejoras Futuras

- [ ] AutenticaciÃ³n JWT (infraestructura lista)
- [ ] Rate limiting
- [ ] Webhooks para notificaciones
- [ ] Worker para procesar eventos del Outbox
- [ ] Saga pattern para compensaciones
- [ ] IntegraciÃ³n con Stripe real
- [ ] Tests e2e con Playwright
- [ ] CI/CD pipeline
- [ ] OpenAPI/Swagger UI
- [ ] Logging estructurado con ELK

## ðŸ“„ Licencia

MIT

## ðŸ‘¥ Contribuir

Pull requests son bienvenidos. Para cambios mayores, por favor abre un issue primero.

---

Desarrollado con â¤ï¸ usando arquitectura Clean y buenas prÃ¡cticas


