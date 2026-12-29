.PHONY: setup up down logs lint format test dbt-build

setup:   ## Install dependencies
	uv sync
up:      ## Start Postgres and MinIO
	docker compose up -d --wait postgres minio
down:    ## Stop containers; data is kept
	docker compose down
logs:
	docker compose logs -f
lint:
	uv run ruff check .
	uv run ruff format --check .
format:
	uv run ruff check --fix .
	uv run ruff format .
test:
	uv run pytest
dbt-build:  ## Run dbt build (needs `make up` and a local .env)
	uv run --group dbt dotenv run -- dbt build --project-dir dbt --profiles-dir dbt
