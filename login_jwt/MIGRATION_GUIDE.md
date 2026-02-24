# 🔄 Guía de Migración - De Código Monolítico a Modular

Esta guía te ayudará a migrar del código antiguo (todo en un archivo) al nuevo código modular.

## 📋 Cambios Principales

### 1. Estructura de Archivos

#### Antes (Todo en un archivo):
```
app.py  (500+ líneas)
config.py
models.py
```

#### Después (Modular):
```
todo_app/
├── app.py
├── config.py
├── models.py
├── extensions.py
├── routes/
│   ├── __init__.py
│   ├── auth.py
│   └── tasks.py
└── utils/
    ├── __init__.py
    ├── decorators.py
    ├── helpers.py
    └── error_handlers.py
```

### 2. Cambios en Endpoints

#### Autenticación:
- **Antes**: `/register`, `/login`
- **Después**: `/auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/me`

#### Tareas:
- **Antes**: `/crud/task`, `/crud/tasks`
- **Después**: `/api/tasks`, `/api/tasks/<id>`

### 3. Cambios en Modelos

#### Campo `password` renombrado a `password_hash`
```python
# Antes
user.password

# Después
user.password_hash
```

#### Nuevos campos en User:
- `username`
- `first_name`, `last_name`
- `is_active`, `is_verified`
- `failed_login_attempts`
- `last_login`
- `created_at`, `updated_at`

#### Nuevos campos en Task:
- `priority` (low, medium, high)
- `due_date`
- `completed_at`
- `created_at`, `updated_at`

#### Nuevo modelo:
- `RefreshToken` para gestión de tokens JWT

## 🚀 Proceso de Migración Paso a Paso

### Paso 1: Backup de Datos

```bash
# Si usas SQLite
cp todo_dev.db todo_dev.db.backup

# Si usas PostgreSQL
pg_dump your_database > backup.sql
```

### Paso 2: Crear Nueva Estructura

```bash
# Crear directorios
mkdir routes
mkdir utils

# Crear archivos __init__.py
touch routes/__init__.py
touch utils/__init__.py
```

### Paso 3: Copiar Archivos Mejorados

1. Reemplaza `config.py` con la nueva versión
2. Reemplaza `models.py` con la nueva versión
3. Crea `extensions.py`
4. Crea los archivos en `routes/`
5. Crea los archivos en `utils/`
6. Reemplaza `app.py` con la nueva versión

### Paso 4: Actualizar Variables de Entorno

```bash
# Crear .env desde .env.example
cp .env.example .env

# Editar .env con tus valores
nano .env  # o tu editor preferido
```

### Paso 5: Migrar Base de Datos

Si tienes datos existentes, necesitas migrar la base de datos:

#### Opción A: Migración Manual con Script

Crea `migrate_db.py`:

```python
from app import create_app
from extensions import db
from models import User, Task
from datetime import datetime, timezone

app = create_app('development')

with app.app_context():
    # Agregar nuevas columnas a tablas existentes
    # NOTA: Esto es un ejemplo, ajusta según tu base de datos
    
    # Para SQLite, es más fácil crear tablas nuevas
    # y copiar datos
    
    # 1. Hacer backup de datos existentes
    users_data = []
    tasks_data = []
    
    # Leer datos antiguos...
    # (implementa según tu estructura antigua)
    
    # 2. Eliminar tablas antiguas
    db.drop_all()
    
    # 3. Crear nuevas tablas
    db.create_all()
    
    # 4. Insertar datos con nuevos campos
    for user_data in users_data:
        user = User(
            email=user_data['email'],
            password=user_data['password']  # Ya está hasheado
        )
        # No volver a hashear la contraseña
        user.password_hash = user_data['password']
        db.session.add(user)
    
    db.session.commit()
    
    print("Migration completed!")
```

#### Opción B: Usar Flask-Migrate (Recomendado)

```bash
# Instalar Flask-Migrate
pip install Flask-Migrate

# Inicializar
flask db init

# Crear migración automática
flask db migrate -m "Add new fields to User and Task models"

# Revisar el archivo de migración generado en migrations/versions/

# Aplicar migración
flask db upgrade
```

### Paso 6: Actualizar Cliente Frontend

Si tienes un frontend, actualiza las llamadas a la API:

#### Registro:
```javascript
// Antes
fetch('/register', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({email, password})
})

// Después
fetch('/auth/register', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    email,
    password,
    username,  // opcional
    first_name,  // opcional
    last_name  // opcional
  })
})
```

#### Login:
```javascript
// Antes
fetch('/login', ...)

// Después
fetch('/auth/login', ...)
// La respuesta ahora incluye access_token y refresh_token
```

#### Tareas:
```javascript
// Antes
fetch('/crud/tasks', {
  headers: {'Authorization': `Bearer ${token}`}
})

// Después
fetch('/api/tasks?page=1&per_page=10', {
  headers: {'Authorization': `Bearer ${accessToken}`}
})
```

### Paso 7: Probar la Aplicación

```bash
# Ejecutar la aplicación
python app.py

# Probar endpoints
curl http://localhost:5000/health
curl http://localhost:5000/

# Probar registro
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"Test1234"}'

# Probar login
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"Test1234"}'
```

## 🔄 Cambios en el Flujo de Autenticación

### Antes:
1. Login → Recibir 1 token
2. Usar token hasta que expire
3. Volver a hacer login

### Después:
1. Login → Recibir access_token + refresh_token
2. Usar access_token (expira en 1 hora)
3. Cuando access_token expire, usar refresh_token
4. Recibir nuevo access_token sin volver a hacer login
5. Refresh_token dura 30 días

#### Ejemplo de implementación en Frontend:

```javascript
// Guardar tokens después del login
const { access_token, refresh_token } = await loginResponse.json();
localStorage.setItem('access_token', access_token);
localStorage.setItem('refresh_token', refresh_token);

// Interceptor para refrescar token automáticamente
async function fetchWithAuth(url, options = {}) {
  let token = localStorage.getItem('access_token');
  
  const response = await fetch(url, {
    ...options,
    headers: {
      ...options.headers,
      'Authorization': `Bearer ${token}`
    }
  });
  
  // Si el token expiró (401)
  if (response.status === 401) {
    // Refrescar token
    const refreshToken = localStorage.getItem('refresh_token');
    const refreshResponse = await fetch('/auth/refresh', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${refreshToken}`
      }
    });
    
    if (refreshResponse.ok) {
      const { access_token } = await refreshResponse.json();
      localStorage.setItem('access_token', access_token);
      
      // Reintentar la petición original
      return fetch(url, {
        ...options,
        headers: {
          ...options.headers,
          'Authorization': `Bearer ${access_token}`
        }
      });
    } else {
      // Refresh token también expiró, volver a login
      window.location.href = '/login';
    }
  }
  
  return response;
}
```

## ⚠️ Problemas Comunes y Soluciones

### Problema 1: "Table already exists"
**Solución**: Elimina las tablas antiguas o usa Flask-Migrate

### Problema 2: "User has no attribute 'password'"
**Solución**: Actualiza a `password_hash` en tu código

### Problema 3: CORS errors en frontend
**Solución**: Verifica la configuración en `extensions.py`, agrega tu origen frontend

### Problema 4: "SECRET_KEY required"
**Solución**: Configura las variables de entorno en `.env`

### Problema 5: Migraciones fallan
**Solución**: Usa la opción manual o revisa los archivos de migración generados

## ✅ Checklist de Migración

- [ ] Backup de base de datos realizado
- [ ] Nueva estructura de carpetas creada
- [ ] Todos los archivos nuevos copiados
- [ ] Variables de entorno configuradas
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)
- [ ] Base de datos migrada
- [ ] Aplicación ejecutándose sin errores
- [ ] Endpoints de autenticación funcionando
- [ ] Endpoints de tareas funcionando
- [ ] Frontend actualizado (si aplica)
- [ ] Tests ejecutados exitosamente

## 🎉 Beneficios de la Migración

1. ✅ Código más mantenible y organizado
2. ✅ Mejor seguridad con refresh tokens
3. ✅ Validaciones robustas
4. ✅ Fácil de escalar y agregar funcionalidades
5. ✅ Mejor manejo de errores
6. ✅ Preparado para producción
7. ✅ Testing más sencillo

## 📞 Soporte

Si encuentras problemas durante la migración:
1. Revisa los logs de la aplicación
2. Verifica que todas las dependencias estén instaladas
3. Consulta la documentación en README.md
4. Abre un issue en el repositorio