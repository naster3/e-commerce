# ðŸ›’ Shopping Cart Service

> Nota: este repo usa un unico entorno Python compartido en `/.venv` y un unico `requirements.txt` en la raiz.

Servicio completo de carrito de compras para e-commerce de tienda de ropa, implementado con arquitectura limpia (Clean Architecture) y mejores prÃ¡cticas de desarrollo.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![React](https://img.shields.io/badge/React-18.2-blue.svg)](https://react.dev)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## ðŸ“‘ Tabla de Contenidos

- [CaracterÃ­sticas](#caracterÃ­sticas)
- [Arquitectura](#arquitectura)
- [Stack TecnolÃ³gico](#stack-tecnolÃ³gico)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Requisitos Previos](#requisitos-previos)
- [InstalaciÃ³n y ConfiguraciÃ³n](#instalaciÃ³n-y-configuraciÃ³n)
- [EjecuciÃ³n](#ejecuciÃ³n)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Diagramas](#diagramas)
- [Reglas de Negocio](#reglas-de-negocio)
- [Roadmap](#roadmap)

---

## âœ¨ CaracterÃ­sticas

### Backend (API Flask)
- âœ… **Arquitectura Limpia** (Clean/Hexagonal) con capas bien definidas
- âœ… **Patrones de DiseÃ±o**: Repository, Unit of Work, Factory, Domain Events
- âœ… **ValidaciÃ³n robusta** con Pydantic
- âœ… **ORM** SQLAlchemy 2.x con soporte para PostgreSQL y SQLite
- âœ… **Cache** con Redis para optimizar rendimiento
- âœ… **API RESTful** con versionado (`/api/v1`)
- âœ… **Logging estructurado** con correlation IDs
- âœ… **Tests** con cobertura >85% (pytest)
- âœ… **Impuestos** ITBIS 18% (RepÃºblica Dominicana)

### Frontend (React + Vite)
- âœ… **Compound Components Pattern** para UI reutilizable
- âœ… **State Management** con Redux Toolkit
- âœ… **Data Fetching** con TanStack Query
- âœ… **Tailwind CSS** para estilos
- âœ… **Optimistic Updates** para mejor UX
- âœ… **Accesibilidad** (a11y) con navegaciÃ³n por teclado y ARIA
- âœ… **Persistencia** del carrito en localStorage

---

## ðŸ—ï¸ Arquitectura

### Backend - Clean Architecture

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚            API Layer (Routes)               â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”   â”‚
â”‚  â”‚     Flask Blueprints (v1)           â”‚   â”‚
â”‚  â”‚  - /carts, /items, /health          â”‚   â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜   â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                  â”‚
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â–¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚        Application Layer (Use Cases)        â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”   â”‚
â”‚  â”‚      CartService                    â”‚   â”‚
â”‚  â”‚  - create_cart()                    â”‚   â”‚
â”‚  â”‚  - add_item()                       â”‚   â”‚
â”‚  â”‚  - checkout()                       â”‚   â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜   â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                  â”‚
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â–¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚         Domain Layer (Business Logic)       â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”   â”‚
â”‚  â”‚  Entities: Cart, CartItem           â”‚   â”‚
â”‚  â”‚  Value Objects: Money, SKU          â”‚   â”‚
â”‚  â”‚  Domain Events                      â”‚   â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜   â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                  â”‚
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â–¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚       Infrastructure Layer (Technical)      â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”   â”‚
â”‚  â”‚  Repositories (SQLAlchemy)          â”‚   â”‚
â”‚  â”‚  Unit of Work                       â”‚   â”‚
â”‚  â”‚  Cache (Redis)                      â”‚   â”‚
â”‚  â”‚  Message Bus                        â”‚   â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜   â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

### Frontend - Component Architecture

```
App
â”œâ”€â”€ Redux Store (Global State)
â”‚   â””â”€â”€ cart.slice
â”œâ”€â”€ TanStack Query (Server State)
â”‚   â””â”€â”€ hooks.js
â””â”€â”€ Pages
    â””â”€â”€ CartPage
        â””â”€â”€ Cart (Compound Component)
            â”œâ”€â”€ Cart.Count
            â”œâ”€â”€ Cart.List
            â”‚   â””â”€â”€ Cart.Item
            â”œâ”€â”€ Cart.Summary
            â””â”€â”€ Cart.Actions
```

---

## ðŸ› ï¸ Stack TecnolÃ³gico

### Backend
- **Framework**: Flask 3.0+
- **ORM**: SQLAlchemy 2.0+
- **Validation**: Pydantic 2.5+
- **Database**: PostgreSQL / SQLite
- **Cache**: Redis 5.0+
- **Testing**: pytest, pytest-cov
- **Linting**: black, ruff

### Frontend
- **Framework**: React 18.2
- **Build Tool**: Vite 5.0
- **State Management**: Redux Toolkit 2.0
- **Data Fetching**: TanStack Query 5.0
- **Styling**: Tailwind CSS 3.3
- **HTTP Client**: Axios 1.6
- **Testing**: Vitest, Testing Library

### DevOps
- **Containerization**: Docker, Docker Compose
- **CI/CD**: GitHub Actions (ready)

---

## ðŸ“‚ Estructura del Proyecto

```
shopping-cart-service/
â”œâ”€â”€ api/                          # Backend Flask
â”‚   â”œâ”€â”€ api/                      # Routes/Blueprints
â”‚   â”‚   â””â”€â”€ v1/
â”‚   â”‚       â”œâ”€â”€ carts.py
â”‚   â”‚       â”œâ”€â”€ health.py
â”‚   â”‚       â””â”€â”€ __init__.py
â”‚   â”œâ”€â”€ application/              # Use Cases/Services
â”‚   â”‚   â”œâ”€â”€ cart_service.py
â”‚   â”‚   â””â”€â”€ __init__.py
â”‚   â”œâ”€â”€ domain/                   # Domain Layer
â”‚   â”‚   â”œâ”€â”€ entities.py           # Cart, CartItem, Money, SKU
â”‚   â”‚   â”œâ”€â”€ events.py             # Domain Events
â”‚   â”‚   â”œâ”€â”€ exceptions.py         # Domain Exceptions
â”‚   â”‚   â””â”€â”€ __init__.py
â”‚   â”œâ”€â”€ infrastructure/           # Technical Layer
â”‚   â”‚   â”œâ”€â”€ db.py                 # Database config
â”‚   â”‚   â”œâ”€â”€ models.py             # SQLAlchemy models
â”‚   â”‚   â”œâ”€â”€ repositories.py       # Repository pattern
â”‚   â”‚   â”œâ”€â”€ unit_of_work.py       # UoW pattern
â”‚   â”‚   â”œâ”€â”€ cache.py              # Redis cache
â”‚   â”‚   â”œâ”€â”€ message_bus.py        # Event bus
â”‚   â”‚   â””â”€â”€ __init__.py
â”‚   â”œâ”€â”€ schemas/                  # Pydantic schemas
â”‚   â”‚   â”œâ”€â”€ cart_schemas.py
â”‚   â”‚   â””â”€â”€ __init__.py
â”‚   â”œâ”€â”€ tests/                    # Tests
â”‚   â”‚   â”œâ”€â”€ unit/
â”‚   â”‚   â”‚   â””â”€â”€ test_entities.py
â”‚   â”‚   â”œâ”€â”€ integration/
â”‚   â”‚   â”‚   â””â”€â”€ test_cart_api.py
â”‚   â”‚   â””â”€â”€ conftest.py
â”‚   â”œâ”€â”€ app.py                    # Flask app
â”‚   â”œâ”€â”€ requirements.txt
â”‚   â”œâ”€â”€ pyproject.toml
â”‚   â””â”€â”€ Dockerfile
â”œâ”€â”€ web/                          # Frontend React
â”‚   â”œâ”€â”€ src/
â”‚   â”‚   â”œâ”€â”€ app/                  # App config
â”‚   â”‚   â”‚   â”œâ”€â”€ store.js          # Redux store
â”‚   â”‚   â”‚   â””â”€â”€ queryClient.js    # TanStack Query
â”‚   â”‚   â”œâ”€â”€ features/cart/
â”‚   â”‚   â”‚   â”œâ”€â”€ api.js            # API client
â”‚   â”‚   â”‚   â”œâ”€â”€ hooks.js          # Custom hooks
â”‚   â”‚   â”‚   â”œâ”€â”€ cart.slice.js     # Redux slice
â”‚   â”‚   â”‚   â””â”€â”€ components/
â”‚   â”‚   â”‚       â”œâ”€â”€ Cart.jsx
â”‚   â”‚   â”‚       â”œâ”€â”€ Cart.Count.jsx
â”‚   â”‚   â”‚       â”œâ”€â”€ Cart.List.jsx
â”‚   â”‚   â”‚       â”œâ”€â”€ Cart.Item.jsx
â”‚   â”‚   â”‚       â”œâ”€â”€ Cart.Summary.jsx
â”‚   â”‚   â”‚       â”œâ”€â”€ Cart.Actions.jsx
â”‚   â”‚   â”‚       â””â”€â”€ index.js
â”‚   â”‚   â”œâ”€â”€ pages/
â”‚   â”‚   â”‚   â””â”€â”€ CartPage.jsx
â”‚   â”‚   â”œâ”€â”€ styles/
â”‚   â”‚   â”‚   â””â”€â”€ index.css
â”‚   â”‚   â”œâ”€â”€ App.jsx
â”‚   â”‚   â””â”€â”€ main.jsx
â”‚   â”œâ”€â”€ index.html
â”‚   â”œâ”€â”€ vite.config.js
â”‚   â”œâ”€â”€ tailwind.config.js
â”‚   â”œâ”€â”€ package.json
â”‚   â””â”€â”€ Dockerfile
â”œâ”€â”€ docker-compose.yml
â”œâ”€â”€ Makefile
â”œâ”€â”€ .env.example
â””â”€â”€ README.md
```

---

## ðŸ“‹ Requisitos Previos

- **Python** 3.11+
- **Node.js** 20+
- **Docker** y **Docker Compose** (opcional)
- **PostgreSQL** 15+ (opcional, puede usar SQLite)
- **Redis** 7+ (opcional)

---

## ðŸš€ InstalaciÃ³n y ConfiguraciÃ³n

### OpciÃ³n 1: Docker Compose (Recomendado)

```bash
# Clonar repositorio
git clone <repo-url>
cd shopping-cart-service

# Copiar variables de entorno
cp .env.example .env

# Levantar servicios
make up
# o
docker-compose up -d

# Ver logs
make logs
```

### OpciÃ³n 2: Desarrollo Local

#### Backend

```bash
cd api

# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\\Scripts\\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp ../.env.example .env

# Ejecutar migraciones (si aplica)
# alembic upgrade head

# Iniciar servidor
python app.py
```

Backend estarÃ¡ disponible en: http://localhost:5000

#### Frontend

```bash
cd web

# Instalar dependencias
npm install

# Crear archivo de variables de entorno
echo "VITE_API_URL=http://localhost:5000/api/v1" > .env

# Iniciar servidor de desarrollo
npm run dev
```

Frontend estarÃ¡ disponible en: http://localhost:3000

---

## ðŸŽ® EjecuciÃ³n

### Comandos del Makefile

```bash
# Instalar todas las dependencias
make install

# Desarrollo local (sin Docker)
make dev

# Docker Compose
make up          # Levantar servicios
make down        # Detener servicios
make logs        # Ver logs
make build       # Construir imÃ¡genes

# Tests
make test        # Ejecutar todos los tests

# Linting
make lint        # Ejecutar linters

# Limpieza
make clean       # Limpiar archivos temporales
```

### URLs de Servicios

- **Backend API**: http://localhost:5000
- **Frontend**: http://localhost:3000
- **Health Check**: http://localhost:5000/api/v1/health
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

---

## ðŸ“š API Documentation

### Base URL
```
http://localhost:5000/api/v1
```

### Endpoints

#### Health Check
```http
GET /health
```

#### Crear Carrito
```http
POST /carts
Content-Type: application/json

{
  "user_id": "user123",      # Opcional
  "currency": "DOP"           # Default: DOP
}

Response: 201 Created
{
  "id": "uuid",
  "user_id": "user123",
  "currency": "DOP",
  "items": [],
  "subtotal": {"amount": "0.00", "currency": "DOP"},
  ...
}
```

#### Obtener Carrito
```http
GET /carts/{cart_id}

Response: 200 OK
```

#### Agregar Item
```http
POST /carts/{cart_id}/items
Content-Type: application/json

{
  "sku": "SHIRT-001",
  "name": "Camisa azul",
  "qty": 2,
  "unit_price": "29.99"
}

Response: 200 OK
```

#### Actualizar Cantidad
```http
PATCH /carts/{cart_id}/items/{item_id}
Content-Type: application/json

{
  "qty": 5
}

Response: 200 OK
```

#### Eliminar Item
```http
DELETE /carts/{cart_id}/items/{item_id}

Response: 200 OK
```

#### Calcular Precios
```http
GET /carts/{cart_id}/prices

Response: 200 OK
# Calcula y retorna el carrito con impuestos (ITBIS 18%)
```

#### Checkout
```http
POST /carts/{cart_id}/checkout

Response: 200 OK
# Marca el carrito como checked_out
```

#### Fusionar Carritos
```http
POST /carts/{target_cart_id}/merge
Content-Type: application/json

{
  "source_cart_id": "uuid"
}

Response: 200 OK
```

---

## ðŸ§ª Testing

### Backend (pytest)

```bash
cd api

# Ejecutar todos los tests
pytest

# Con cobertura
pytest --cov=. --cov-report=html

# Tests especÃ­ficos
pytest tests/unit/test_entities.py
pytest tests/integration/test_cart_api.py
```

**Cobertura objetivo**: â‰¥85%

### Frontend (Vitest)

```bash
cd web

# Ejecutar tests
npm test

# Con UI
npm run test:ui

# Con cobertura
npm run test:coverage
```

**Cobertura objetivo**: â‰¥80%

---

## ðŸ“Š Diagramas

### Diagrama de Secuencia: Agregar Item

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Service
    participant Repository
    participant DB
    participant Cache

    User->>Frontend: Click "Agregar al carrito"
    Frontend->>API: POST /carts/{id}/items
    API->>Service: add_item_to_cart()
    Service->>Repository: find_by_id(cart_id)
    Repository->>DB: SELECT cart
    DB-->>Repository: cart data
    Repository-->>Service: Cart entity
    Service->>Service: cart.add_item()
    Service->>Repository: save(cart)
    Repository->>DB: UPDATE cart
    DB-->>Repository: success
    Repository-->>Service: updated cart
    Service->>Cache: invalidate(cart_id)
    Service->>API: Cart entity
    API-->>Frontend: 200 OK + cart JSON
    Frontend->>Frontend: Update Redux store
    Frontend-->>User: UI actualizada
```

### Diagrama de Secuencia: Merge Carts (Login)

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Service
    participant Repository

    User->>Frontend: Login exitoso
    Frontend->>Frontend: Get anonymous cart_id from localStorage
    Frontend->>Frontend: Get user_cart_id from server
    Frontend->>API: POST /carts/{user_cart_id}/merge
    Note over Frontend,API: { source_cart_id: anonymous_cart_id }
    API->>Service: merge_carts()
    Service->>Repository: find_by_id(user_cart_id)
    Service->>Repository: find_by_id(anonymous_cart_id)
    Service->>Service: user_cart.merge_with(anon_cart)
    Service->>Repository: save(user_cart)
    Service->>Repository: save(anon_cart as MERGED)
    Service-->>API: merged cart
    API-->>Frontend: 200 OK + merged cart
    Frontend->>Frontend: Update localStorage with user_cart_id
    Frontend-->>User: Carrito fusionado
```

---

## ðŸ“– Reglas de Negocio

### Carrito
- Un carrito puede estar en estados: `active`, `merged`, `checked_out`
- Solo carritos `active` pueden ser modificados
- Un carrito sin items no puede hacer checkout
- La currency del carrito no puede cambiarse despuÃ©s de creado

### Items
- Cantidad mÃ­nima: 1
- Cantidad mÃ¡xima: 10 por item
- No se permite agregar items con diferente currency al carrito
- Si se agrega un item que ya existe (mismo SKU), se suma la cantidad

### Precios e Impuestos
- **ITBIS** (RepÃºblica Dominicana): 18% sobre subtotal
- El ITBIS NO se aplica al costo de envÃ­o
- FÃ³rmula: `Grand Total = Subtotal - Descuentos + ITBIS + EnvÃ­o`

### Checkout
- Valida que el carrito tenga items
- Valida que el grand total sea > 0
- Marca el carrito como `checked_out`
- (Futuro) Verifica inventario disponible

---

## ðŸ”§ ConfiguraciÃ³n Avanzada

### Variables de Entorno

Ver `.env.example` para todas las variables disponibles.

### Cache (Redis)

El cache se usa para:
- Lecturas de carritos (TTL: 5 minutos)
- Rate limiting (futuro)

Se invalida automÃ¡ticamente al mutar el carrito.

### Logging

Los logs incluyen:
- Correlation ID para trazabilidad
- Timestamp
- Level (INFO, ERROR, etc.)
- Mensaje estructurado

---

## ðŸ—ºï¸ Roadmap

### VersiÃ³n 1.1
- [ ] IntegraciÃ³n con servicio de inventario
- [ ] Sistema de cupones completo
- [ ] Webhook para notificaciones
- [ ] Rate limiting con Redis

### VersiÃ³n 1.2
- [ ] Multi-currency con conversiÃ³n automÃ¡tica
- [ ] Saved for later (guardar para despuÃ©s)
- [ ] Recomendaciones de productos

### VersiÃ³n 2.0
- [ ] Microservicios (separar pricing, inventory)
- [ ] Event sourcing completo
- [ ] GraphQL API
- [ ] InternacionalizaciÃ³n completa (i18n)

---

## ðŸ¤ ContribuciÃ³n

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/amazing-feature`)
3. Commit tus cambios (`git commit -m 'Add amazing feature'`)
4. Push a la rama (`git push origin feature/amazing-feature`)
5. Abre un Pull Request

---

## ðŸ“„ Licencia

Este proyecto estÃ¡ bajo la Licencia MIT. Ver el archivo `LICENSE` para mÃ¡s detalles.

---

## ðŸ‘¥ Equipo

Desarrollado con â¤ï¸ por el Shopping Cart Team

---

## ðŸ“ž Soporte

Para preguntas o issues, por favor abrir un issue en GitHub.

---

**Â¡Gracias por usar Shopping Cart Service!** ðŸ›’âœ¨


