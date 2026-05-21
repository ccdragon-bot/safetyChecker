.PHONY: dev lint format test run web seed

dev:
	uv sync --all-groups

lint:
	uv run ruff format --check .
	uv run ruff check .
	uv run ty check src

format:
	uv run ruff format .
	uv run ruff check --fix .

test:
	uv run pytest

run:
	uv run paperhub list

web:
	uv run paperhub-web

seed:
	uv run python scripts/seed_demo.py
