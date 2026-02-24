.PHONY: help build up down restart logs test clean

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

build: ## Build all Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d
	@echo "Services started. Access the web panel at http://localhost:3000"
	@echo "API available at http://localhost:8000"
	@echo "Grafana available at http://localhost:3001 (admin/admin)"
	@echo "RabbitMQ Management at http://localhost:15672 (guest/guest)"

down: ## Stop all services
	docker-compose down

restart: down up ## Restart all services

logs: ## Show logs from all services
	docker-compose logs -f

logs-api: ## Show logs from API service
	docker-compose logs -f api

logs-web: ## Show logs from web service
	docker-compose logs -f web

ps: ## Show running containers
	docker-compose ps

test: ## Run backend tests
	cd backend && pytest

test-coverage: ## Run backend tests with coverage
	cd backend && pytest --cov=. --cov-report=html

lint-backend: ## Lint backend code
	cd backend && flake8 . && black --check . && isort --check .

format-backend: ## Format backend code
	cd backend && black . && isort .

lint-frontend: ## Lint frontend code
	cd frontend && npm run lint

test-frontend: ## Run frontend tests
	cd frontend && npm test

clean: ## Remove containers, volumes, and images
	docker-compose down -v --rmi all

shell-api: ## Open shell in API container
	docker-compose exec api /bin/bash

shell-db: ## Open PostgreSQL shell
	docker-compose exec db psql -U notif_user -d notifications

shell-redis: ## Open Redis CLI
	docker-compose exec redis redis-cli

# Database migrations
migrate-create: ## Create a new migration (usage: make migrate-create name=migration_name)
	cd backend && alembic revision --autogenerate -m "$(name)"

migrate-up: ## Apply all pending migrations
	cd backend && alembic upgrade head

migrate-down: ## Revert last migration
	cd backend && alembic downgrade -1

# Development
dev-backend: ## Run backend in development mode
	cd backend && FLASK_ENV=development python app.py

dev-frontend: ## Run frontend in development mode
	cd frontend && npm run dev

# Testing webhooks
test-webhook-order: ## Send test webhook for order.paid event
	curl -X POST http://localhost:8000/api/v1/webhooks/order-service \
		-H "Content-Type: application/json" \
		-H "X-API-Key: xyz123" \
		-d '{"event_id":"test-order-001","event_name":"order.paid","occurred_at":"2025-10-28T13:45:00Z","source":"order-service","version":"1.0","data":{"user_id":"user123","email":"test@example.com","phone_e164":"+18095551234","order_id":"ord_123","order_total":149.90,"currency":"USD"},"meta":{"locale":"es-DO","channel_preferences":["email","sms"],"dedupe_key":"order.paid:ord_123:user123"}}'

test-webhook-payment: ## Send test webhook for payment.failed event
	curl -X POST http://localhost:8000/api/v1/webhooks/payment-service \
		-H "Content-Type: application/json" \
		-H "X-API-Key: abc456" \
		-d '{"event_id":"test-payment-001","event_name":"payment.failed","occurred_at":"2025-10-28T13:45:00Z","source":"payment-service","version":"1.0","data":{"user_id":"user123","email":"test@example.com","payment_id":"pay_123","amount":149.90,"currency":"USD","reason":"insufficient_funds"},"meta":{"locale":"en","channel_preferences":["email"],"dedupe_key":"payment.failed:pay_123:user123"}}'

# RabbitMQ
rabbitmq-setup: ## Setup RabbitMQ exchanges and queues
	@echo "Setting up RabbitMQ exchanges and queues..."
	docker-compose exec mq rabbitmqadmin declare exchange name=order.events type=topic durable=true
	docker-compose exec mq rabbitmqadmin declare exchange name=payment.events type=topic durable=true
	docker-compose exec mq rabbitmqadmin declare exchange name=user.events type=topic durable=true
	docker-compose exec mq rabbitmqadmin declare queue name=notif.order durable=true
	docker-compose exec mq rabbitmqadmin declare queue name=notif.payment durable=true
	docker-compose exec mq rabbitmqadmin declare queue name=notif.user durable=true
	docker-compose exec mq rabbitmqadmin declare queue name=notif.dlq durable=true
	docker-compose exec mq rabbitmqadmin declare binding source=order.events destination=notif.order routing_key="order.*"
	docker-compose exec mq rabbitmqadmin declare binding source=payment.events destination=notif.payment routing_key="payment.*"
	docker-compose exec mq rabbitmqadmin declare binding source=user.events destination=notif.user routing_key="user.*"
	@echo "RabbitMQ setup complete!"

# Health checks
health: ## Check health of all services
	@echo "Checking API health..."
	@curl -f http://localhost:8000/api/v1/health || echo "API is down"
	@echo "\nChecking database..."
	@docker-compose exec db pg_isready -U notif_user || echo "Database is down"
	@echo "\nChecking Redis..."
	@docker-compose exec redis redis-cli ping || echo "Redis is down"

# Monitoring
grafana-open: ## Open Grafana in browser
	@open http://localhost:3001 || xdg-open http://localhost:3001 || echo "Open http://localhost:3001 in your browser"

prometheus-open: ## Open Prometheus in browser
	@open http://localhost:9090 || xdg-open http://localhost:9090 || echo "Open http://localhost:9090 in your browser"

rabbitmq-open: ## Open RabbitMQ Management in browser
	@open http://localhost:15672 || xdg-open http://localhost:15672 || echo "Open http://localhost:15672 in your browser"
