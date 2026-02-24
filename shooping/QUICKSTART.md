# ðŸš€ GuÃ­a de Inicio RÃ¡pido - Shopping Cart Service

> Nota: este repo usa un unico entorno Python compartido en `/.venv` y un unico `requirements.txt` en la raiz.

## âš¡ Inicio en 5 minutos

### OpciÃ³n 1: Docker (MÃ¡s fÃ¡cil)

```bash
# 1. Entrar al directorio
cd shopping-cart-service

# 2. Levantar servicios
docker-compose up -d

# 3. Esperar ~30 segundos para que inicien los servicios

# 4. Abrir en el navegador
# Backend API: http://localhost:5000
# Frontend: http://localhost:3000
```

### OpciÃ³n 2: Desarrollo Local

#### Backend (Terminal 1)
```bash
cd shopping-cart-service/api

# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate

# Instalar dependencias
pip install -r requirements.txt

# Iniciar servidor
python app.py
```

#### Frontend (Terminal 2)
```bash
cd shopping-cart-service/web

# Instalar dependencias
npm install

# Iniciar servidor
npm run dev
```

---

## ðŸŽ¯ Probar el Servicio

### 1. Health Check
```bash
curl http://localhost:5000/api/v1/health
```

### 2. Crear un carrito
```bash
curl -X POST http://localhost:5000/api/v1/carts \
  -H "Content-Type: application/json" \
  -d '{"currency": "DOP"}'
```

### 3. Agregar un item
```bash
# Reemplaza {CART_ID} con el ID del paso anterior
curl -X POST http://localhost:5000/api/v1/carts/{CART_ID}/items \
  -H "Content-Type: application/json" \
  -d '{
    "sku": "SHIRT-001",
    "name": "Camisa azul",
    "qty": 2,
    "unit_price": "29.99"
  }'
```

### 4. Ver carrito en el navegador
Abrir: http://localhost:3000

---

## ðŸ“ Estructura Importante

```
shopping-cart-service/
â”œâ”€â”€ api/              # Backend Flask
â”‚   â”œâ”€â”€ app.py        # Punto de entrada
â”‚   â”œâ”€â”€ domain/       # LÃ³gica de negocio
â”‚   â”œâ”€â”€ application/  # Casos de uso
â”‚   â””â”€â”€ tests/        # Tests
â”œâ”€â”€ web/              # Frontend React
â”‚   â””â”€â”€ src/
â”‚       â”œâ”€â”€ features/cart/  # Funcionalidad del carrito
â”‚       â””â”€â”€ pages/          # PÃ¡ginas
â”œâ”€â”€ docker-compose.yml      # ConfiguraciÃ³n Docker
â”œâ”€â”€ Makefile               # Comandos Ãºtiles
â””â”€â”€ README.md             # DocumentaciÃ³n completa
```

---

## ðŸ› ï¸ Comandos Ãštiles

```bash
# Con Makefile
make help      # Ver todos los comandos
make install   # Instalar dependencias
make dev       # Desarrollo local
make test      # Ejecutar tests
make up        # Docker Compose up
make down      # Docker Compose down
make logs      # Ver logs

# Backend directo
cd api && python app.py
cd api && pytest

# Frontend directo
cd web && npm run dev
cd web && npm test
```

---

## ðŸŽ¨ Frontend Features

- âœ… **Agregar productos** al carrito
- âœ… **Modificar cantidades** (1-10 por item)
- âœ… **Eliminar productos**
- âœ… **Ver totales** en tiempo real
- âœ… **Calcular impuestos** (ITBIS 18%)
- âœ… **Checkout** simulado
- âœ… **Persistencia** en localStorage

---

## ðŸ”§ ConfiguraciÃ³n

### Variables de Entorno (.env)

```bash
# Backend (api/.env)
DATABASE_URL=sqlite:///./cart_service.db
REDIS_ENABLED=false
FLASK_ENV=development
PORT=5000

# Frontend (web/.env)
VITE_API_URL=http://localhost:5000/api/v1
```

---

## ðŸ“Š Testing

```bash
# Backend (cobertura >85%)
cd api
pytest --cov=. --cov-report=html

# Frontend (cobertura >80%)
cd web
npm test -- --coverage
```

---

## ðŸ› Troubleshooting

### Puerto 5000 ocupado
```bash
# Cambiar puerto en .env
PORT=5001

# O detener el proceso que usa el puerto
lsof -ti:5000 | xargs kill -9  # Linux/Mac
```

### Dependencias faltantes
```bash
# Backend
cd api && pip install -r requirements.txt

# Frontend
cd web && rm -rf node_modules && npm install
```

### Docker no inicia
```bash
# Reconstruir imÃ¡genes
docker-compose build --no-cache
docker-compose up -d
```

---

## ðŸ“š Recursos

- **README completo**: [README.md](README.md)
- **API Docs**: http://localhost:5000/api/v1/docs
- **Health Check**: http://localhost:5000/api/v1/health

---

## âœ… Checklist de VerificaciÃ³n

- [ ] Backend responde en http://localhost:5000/api/v1/health
- [ ] Frontend carga en http://localhost:3000
- [ ] Puedo crear un carrito nuevo
- [ ] Puedo agregar productos
- [ ] Puedo modificar cantidades
- [ ] Puedo eliminar productos
- [ ] Veo el total calculado correctamente
- [ ] El checkout funciona

---

## ðŸŽ“ Siguiente Paso

Lee la documentaciÃ³n completa en [README.md](README.md) para:
- Arquitectura detallada
- Patrones de diseÃ±o implementados
- GuÃ­a de contribuciÃ³n
- Roadmap de features

---

**Â¿Listo? Â¡Comienza con `make up` o `make dev`!** ðŸš€


