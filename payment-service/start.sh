#!/bin/bash

# Script de inicio rápido para Payment Service
# Este script configura y ejecuta el proyecto completo

set -e

echo "╔══════════════════════════════════════════════════════╗"
echo "║   Payment Service - Configuración Inicial           ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# Verificar Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker no está instalado. Por favor instala Docker primero."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose no está instalado. Por favor instala Docker Compose primero."
    exit 1
fi

echo "✓ Docker y Docker Compose están instalados"
echo ""

# Verificar archivo .env
if [ ! -f "backend/.env" ]; then
    echo "⚙️  Creando archivo .env desde .env.example..."
    cp backend/.env.example backend/.env
    echo "⚠️  IMPORTANTE: Edita backend/.env con tus credenciales de Stripe/Azul"
    echo "   Presiona Enter para continuar o Ctrl+C para cancelar y editar el archivo"
    read
fi

echo "✓ Archivo .env configurado"
echo ""

# Construir imágenes
echo "🔨 Construyendo imágenes Docker..."
docker-compose build

echo ""
echo "✓ Imágenes construidas exitosamente"
echo ""

# Iniciar servicios
echo "🚀 Iniciando servicios..."
docker-compose up -d

echo ""
echo "✓ Servicios iniciados"
echo ""

# Esperar a que los servicios estén listos
echo "⏳ Esperando a que los servicios estén listos..."
sleep 5

# Verificar estado
echo ""
echo "📊 Estado de los servicios:"
docker-compose ps

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║              Payment Service LISTO                   ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""
echo "🌐 URLs disponibles:"
echo "   Frontend:     http://localhost:3000"
echo "   Backend API:  http://localhost:5000"
echo "   Health Check: http://localhost:5000/health"
echo "   Métricas:     http://localhost:5000/metrics"
echo ""
echo "📝 Comandos útiles:"
echo "   Ver logs:           docker-compose logs -f"
echo "   Detener servicios:  docker-compose down"
echo "   Reiniciar:          docker-compose restart"
echo ""
echo "Para ver los logs en tiempo real ejecuta:"
echo "   docker-compose logs -f"
echo ""
