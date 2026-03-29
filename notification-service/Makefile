.PHONY: help up down restart logs ps test clean dev health

help: ## Show available targets
	@echo "Usage: make [target]"
	@echo ""
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

up: ## Start standalone notification-service stack
	docker compose up -d

down: ## Stop standalone notification-service stack
	docker compose down

restart: down up ## Restart stack

logs: ## Tail stack logs
	docker compose logs -f

ps: ## Show running containers
	docker compose ps

dev: ## Run service locally with shared virtualenv
	..\.venv\Scripts\python.exe app.py

test: ## Run service tests
	..\ .venv\Scripts\python.exe -m pytest tests\unit\test_notification_service_flow.py -q

health: ## Check service health endpoint
	curl http://localhost:8000/api/v1/health

clean: ## Remove standalone stack volumes
	docker compose down -v
