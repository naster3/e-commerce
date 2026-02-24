-- Inicialización de la base de datos PostgreSQL
-- Este script se ejecuta automáticamente cuando se crea el contenedor

-- Crear extensiones útiles
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Crear índices para búsquedas rápidas (se crearán después de que SQLAlchemy cree las tablas)
-- Las tablas son creadas por SQLAlchemy/Flask, este archivo es opcional

-- Comentario: Las tablas 'users' y 'refresh_tokens' serán creadas automáticamente
-- por Flask-SQLAlchemy cuando la aplicación inicie

-- Puedes agregar datos iniciales aquí si lo necesitas
-- Por ejemplo, un usuario administrador:

/*
-- Descomentar si quieres crear un usuario admin inicial
-- Nota: La contraseña debe ser hasheada con bcrypt antes
INSERT INTO users (email, username, password_hash, first_name, last_name, is_active, is_verified, created_at, updated_at)
VALUES (
    'admin@example.com',
    'admin',
    '$2b$12$...',  -- Hash de bcrypt de la contraseña
    'Admin',
    'User',
    true,
    true,
    NOW(),
    NOW()
);
*/