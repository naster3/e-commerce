# ðŸš€ Inicio RÃ¡pido - Order Service

> Nota: este repo usa un unico entorno Python compartido en `/.venv` y un unico `requirements.txt` en la raiz.

## âš¡ Setup en 5 minutos

### 1ï¸âƒ£ Levantar Base de Datos (Docker)
```bash
docker-compose up -d
```

### 2ï¸âƒ£ Backend
```bash
cd backend

# Crear entorno virtual e instalar
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\\Scripts\\activate
pip install -r requirements.txt

# Configurar
cp .env.example .env

# Migrar DB
alembic upgrade head

# (Opcional) Agregar datos de ejemplo
python seed.py

# Ejecutar
python app.py
```

Backend corriendo en: **http://localhost:5000**

### 3ï¸âƒ£ Frontend
```bash
cd frontend

# Instalar
npm install

# Configurar
cp .env.example .env

# Ejecutar
npm run dev
```

Frontend corriendo en: **http://localhost:5173**

---

## ðŸŽ¯ Prueba RÃ¡pida

1. Abre http://localhost:5173
2. VerÃ¡s 3 Ã³rdenes de ejemplo (si ejecutaste seed.py)
3. Click en "Nueva Orden" para crear una
4. Click en cualquier orden para ver detalle
5. Usa los botones de acciÃ³n: Pagar, Enviar, Cancelar
6. Ve el Timeline de eventos

---

## ðŸ“‹ Checklist de VerificaciÃ³n

- [ ] Docker compose levantado
- [ ] Backend en puerto 5000
- [ ] Frontend en puerto 5173
- [ ] Puedes ver la lista de Ã³rdenes
- [ ] Puedes crear una nueva orden
- [ ] Puedes ver el detalle de una orden

---

## ðŸ› Problemas Comunes

**Error de conexiÃ³n a BD:**
```bash
# Verifica que PostgreSQL estÃ© corriendo
docker-compose ps

# O reinicia el contenedor
docker-compose restart
```

**Puerto 5000 ocupado:**
```bash
# Cambia el puerto en backend/.env
FLASK_PORT=5001
```

**Puerto 5173 ocupado:**
```bash
# Vite usa automÃ¡ticamente el siguiente puerto disponible
# O especifica uno en vite.config.js
```

---

## ðŸ“š MÃ¡s InformaciÃ³n

Ver **README.md** para:
- Arquitectura detallada
- Todos los endpoints de API
- Decisiones de diseÃ±o
- Tests
- Mejoras futuras


