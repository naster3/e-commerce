.PHONY: help install dev test lint clean up down logs

help:
	@echo "Shopping Cart Service - Comandos disponibles:"
	@echo ""
	@echo "  make install    - Instala dependencias (backend y frontend)"
	@echo "  make dev        - Inicia desarrollo local (sin Docker)"
	@echo "  make test       - Ejecuta todos los tests"
	@echo "  make lint       - Ejecuta linters"
	@echo "  make clean      - Limpia archivos temporales"
	@echo "  make up         - Levanta servicios con Docker Compose"
	@echo "  make down       - Detiene servicios Docker"
	@echo "  make logs       - Muestra logs de servicios Docker"
	@echo ""

install:
	@echo "Instalando dependencias del backend..."
	cd api && pip install -r requirements.txt
	@echo "Instalando dependencias del frontend..."
	cd web && npm install
	@echo "✓ Dependencias instaladas"

dev:
	@echo "Iniciando servicios en modo desarrollo..."
	@echo "Backend: http://localhost:5000"
	@echo "Frontend: http://localhost:3000"
	cd api && FLASK_ENV=development python app.py & \
	cd web && npm run dev

test:
	@echo "Ejecutando tests del backend..."
	cd api && pytest
	@echo "Ejecutando tests del frontend..."
	cd web && npm test

lint:
	@echo "Ejecutando linters del backend..."
	cd api && black . && ruff check .
	@echo "Ejecutando linters del frontend..."
	cd web && npm run lint

clean:
	@echo "Limpiando archivos temporales..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	rm -rf api/cart_service.db
	@echo "✓ Archivos temporales eliminados"

up:
	@echo "Levantando servicios con Docker Compose..."
	docker-compose up -d
	@echo "✓ Servicios iniciados"
	@echo "Backend: http://localhost:5000"
	@echo "Frontend: http://localhost:3000"

down:
	@echo "Deteniendo servicios Docker..."
	docker-compose down
	@echo "✓ Servicios detenidos"

logs:
	docker-compose logs -f

build:
	@echo "Construyendo imágenes Docker..."
	docker-compose build
	@echo "✓ Imágenes construidas"
