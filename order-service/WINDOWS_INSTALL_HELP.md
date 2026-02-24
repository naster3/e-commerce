# 🔧 Soluciones para Problemas de Instalación en Windows

## Problema: Error con psycopg2-binary

Si ves este error:
```
Error: pg_config executable not found
```

---

## ✅ Solución 1: psycopg v3 (Ya aplicada - RECOMENDADO)

El proyecto ya está actualizado para usar `psycopg[binary]==3.1.18` que tiene mejor soporte para Windows.

**Intenta instalar ahora:**
```bash
cd backend
pip install -r requirements.txt
```

✨ **Ventajas de psycopg v3:**
- Wheels pre-compilados para Windows
- Más moderno y rápido
- Mejor soporte asyncio
- Sintaxis compatible con SQLAlchemy

---

## 🔧 Solución 2: Si psycopg3 falla - Versión específica de psycopg2-binary

Reemplaza en `requirements.txt`:
```
psycopg2-binary==2.9.9
```

Por una de estas versiones con wheels para Windows:

**Para Python 3.11:**
```
psycopg2-binary==2.9.5
```

**Para Python 3.10:**
```
psycopg2-binary==2.9.3
```

**Para Python 3.9:**
```
psycopg2-binary==2.9.1
```

Luego:
```bash
pip install -r requirements.txt
```

---

## 🐘 Solución 3: Instalar PostgreSQL completo (incluye pg_config)

1. **Descargar PostgreSQL** para Windows:
   - https://www.postgresql.org/download/windows/
   - Descargar el instalador oficial

2. **Instalar** con todas las opciones por defecto

3. **Agregar a PATH** (si el instalador no lo hace):
   ```
   C:\Program Files\PostgreSQL\15\bin
   ```

4. **Reiniciar** la terminal

5. **Instalar psycopg2-binary:**
   ```bash
   pip install psycopg2-binary
   ```

---

## 🐍 Solución 4: Usar Python desde Microsoft Store

Python instalado desde Microsoft Store tiene mejor compatibilidad con packages binarios:

1. **Desinstalar** Python actual
2. **Abrir** Microsoft Store
3. **Buscar** "Python 3.11"
4. **Instalar**
5. **Reintentar** instalación

---

## 🐳 Solución 5: Usar Docker para desarrollo (FÁCIL)

Si las soluciones anteriores fallan, usa Docker para todo:

**Crear `docker-compose.dev.yml`:**
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: orders-postgres
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: orders_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend:
    build: ./backend
    container_name: orders-backend
    ports:
      - "5000:5000"
    environment:
      DATABASE_URL: postgresql+psycopg://postgres:postgres@postgres:5432/orders_db
    depends_on:
      - postgres
    volumes:
      - ./backend:/app

volumes:
  postgres_data:
```

**Crear `backend/Dockerfile`:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app.py"]
```

**Ejecutar todo con:**
```bash
docker-compose -f docker-compose.dev.yml up
```

---

## 🔍 Verificar qué Python tienes

```bash
python --version
python -m pip --version
```

---

## 🆘 Si nada funciona

1. **Crear issue** en GitHub del proyecto con:
   - Versión de Python (`python --version`)
   - Sistema operativo (`Windows 10/11`)
   - Error completo

2. **O usar SQLite** temporalmente:

En `backend/config.py` y `backend/infrastructure/db.py`:
```python
DATABASE_URL = 'sqlite:///orders.db'
```

**Nota:** SQLite es solo para desarrollo, no para producción.

---

## ✅ Recomendación Final

**La mejor opción es Solución 1 (psycopg v3)** que ya está aplicada en el proyecto.

Si eso no funciona, prueba en este orden:
1. Solución 2 (versión específica)
2. Solución 4 (Python desde MS Store)
3. Solución 5 (Docker)
