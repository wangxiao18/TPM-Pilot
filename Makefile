.PHONY: help dev build up down logs init migrate test lint format

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Development ──

dev: ## Start all services in development mode
	docker compose --env-file .env -f docker/docker-compose.dev.yml up --build

build: ## Build all Docker images
	docker compose -f docker/docker-compose.yml build

up: ## Start all services (production)
	docker compose -f docker/docker-compose.yml up -d

down: ## Stop all services
	docker compose -f docker/docker-compose.yml down

logs: ## Tail logs from all services
	docker compose -f docker/docker-compose.yml logs -f

restart-%: ## Restart a specific service (make restart-auth)
	docker compose -f docker/docker-compose.yml restart $*

# ── Database ──

migrate: ## Run database migrations
	docker compose -f docker/docker-compose.yml exec auth alembic upgrade head

migrate-create: ## Create a new migration (usage: make migrate-create msg="add users table")
	docker compose -f docker/docker-compose.yml exec auth alembic revision --autogenerate -m "$(msg)"

rollback: ## Rollback last migration
	docker compose -f docker/docker-compose.yml exec auth alembic downgrade -1

# ── Initialization ──

init: ## Initialize a new factory
	@echo "Usage: make init FACTORY=<code> NAME=<name> TYPE=<type> PASS=<password>"
	@bash scripts/factory_init.sh $(FACTORY) "$(NAME)" $(TYPE) $(PASS)

# ── Testing ──

test: ## Run all tests
	pytest tests/ -v

test-unit: ## Run unit tests only
	pytest tests/services/ -v

test-e2e: ## Run e2e tests only
	pytest tests/e2e/ -v

# ── Code Quality ──

lint: ## Run linter
	ruff check services/ plugins/

format: ## Format code
	ruff format services/ plugins/

# ── Maintenance ──

backup: ## Backup database
	@bash scripts/backup.sh

upgrade: ## Upgrade to new version (usage: make upgrade VERSION=v1.1.0)
	@bash scripts/upgrade.sh $(VERSION)

clean: ## Remove all generated files
	docker compose -f docker/docker-compose.yml down -v
	rm -rf web/node_modules web/dist
