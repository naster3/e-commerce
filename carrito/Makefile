.PHONY: help dev test up down logs clean

help:
	@echo "Shopping Cart Service - comandos disponibles:"
	@echo ""
	@echo "  make dev    - Ejecuta el servicio local"
	@echo "  make test   - Ejecuta las pruebas del servicio"
	@echo "  make up     - Levanta stack standalone con docker compose"
	@echo "  make down   - Detiene stack standalone"
	@echo "  make logs   - Muestra logs del stack standalone"
	@echo "  make clean  - Limpia caches y base local del carrito"

dev:
	..\.venv\Scripts\python.exe app.py

test:
	..\.venv\Scripts\python.exe -m pytest tests -q

up:
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f

clean:
	@powershell -Command "Get-ChildItem -Recurse -Directory '.' | Where-Object { $$_.Name -eq '__pycache__' } | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue"
	@powershell -Command "Remove-Item -LiteralPath '..\\.runtime\\data\\cart_service.db' -Force -ErrorAction SilentlyContinue"
