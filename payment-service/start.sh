#!/bin/bash

set -euo pipefail

echo "=============================================="
echo "Payment Service - standalone Docker helper"
echo "=============================================="
echo

if ! command -v docker >/dev/null 2>&1; then
  echo "[ERROR] Docker no esta instalado."
  exit 1
fi

if docker compose version >/dev/null 2>&1; then
  COMPOSE_CMD="docker compose"
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE_CMD="docker-compose"
else
  echo "[ERROR] docker compose no esta disponible."
  exit 1
fi

echo "[OK] Docker disponible"

if [ ! -f ".env" ] && [ -f ".env.production" ]; then
  cp .env.production .env
  echo "[WARN] Se creo .env desde .env.production. Revisa credenciales antes de continuar."
fi

mkdir -p logs

echo "[INFO] Construyendo contenedores..."
$COMPOSE_CMD build

echo "[INFO] Iniciando payment-service y postgres..."
$COMPOSE_CMD up -d

echo
echo "[OK] Servicios iniciados"
echo "API:     http://localhost:5002"
echo "Health:  http://localhost:5002/health"
echo "Ready:   http://localhost:5002/ready"
echo "Metrics: http://localhost:5002/metrics"
echo
echo "Logs:    $COMPOSE_CMD logs -f payment-service"
echo "Stop:    $COMPOSE_CMD down"
