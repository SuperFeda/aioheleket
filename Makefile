
aioheleket_dir := aioheleket
examples_dir := examples
tests_dir := tests
report_dir := htmlcov

# ---------------------------------
# Env
# ---------------------------------

.PHONY: install
install:
	uv sync --locked --all-extras --group dev
	uv run pre-commit install

# ---------------------------------
# Code quality
# ---------------------------------

.PHONY: lint
lint:
	uv run ruff format --check --diff $(aioheleket_dir) $(tests_dir)
	uv run ruff check --show-fixes $(aioheleket_dir) $(tests_dir)
	uv run mypy $(aioheleket_dir) $(tests_dir)

.PHONY: format
format:
	uv run ruff format $(aioheleket_dir) $(tests_dir)
	uv run ruff check --fix $(aioheleket_dir) $(tests_dir)

# ---------------------------------
# Documentation
# ---------------------------------

.PHONY: docs
docs:
	uv run --group docs mkdocs build --strict

.PHONY: docs-serve
docs-serve:
	uv run --group docs mkdocs serve

# ---------------------------------
# Tests
# ---------------------------------

.PHONY: test
test:
	uv run pytest --cov=$(aioheleket_dir) --cov-report=term-missing

.PHONY: test-coverage
test-coverage:
	uv run pytest --cov=$(aioheleket_dir) --cov-report=term-missing --cov-report=html:$(report_dir)

# ---------------------------------
# Docker
# ---------------------------------

.PHONY: docker-build
docker-build:
	docker compose build

.PHONY: docker-shell
docker-shell:
	docker compose run --rm --build cli sh

.PHONY: docker-test
docker-test:
	docker compose run --rm --build test
