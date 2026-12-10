# Project shortcuts. Requires uv, Node 24 and Docker (for the compose targets).
COMPOSE = docker compose -f infra/compose.dev.yml

.PHONY: help install up down logs migrate seed seed-local test test-api test-acceptance test-required

help:
	@echo "Targets: install, up, down, logs, migrate, seed, seed-local, test, test-api, test-acceptance, test-required"

install:
	cd apps/api && uv sync
	cd apps/web && npm install

up:
	$(COMPOSE) up --build -d
	@echo "API: http://localhost:8000  |  Frontend: http://localhost:5173"

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f

migrate:
	$(COMPOSE) exec api python manage.py migrate

seed:
	$(COMPOSE) exec api python manage.py seed_users

seed-local:
	cd apps/api && uv run python manage.py migrate && uv run python manage.py seed_users

test: test-api test-acceptance

test-api:
	cd apps/api && uv run pytest

test-acceptance:
	uv run --project apps/api pytest -c tests/acceptance/pytest.ini tests/acceptance

test-required:
	uv run --project apps/api pytest -c tests/acceptance/pytest.ini tests/acceptance -m required
