
aioheleket_dir := aioheleket
examples_dir := examples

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
	uv run ruff format --check --diff $(aioheleket_dir)
	uv run ruff check --show-fixes $(aioheleket_dir)
	uv run mypy $(aioheleket_dir)

.PHONY: format
format:
	uv run ruff format $(aioheleket_dir)
	uv run ruff check --fix $(aioheleket_dir)

# ---------------------------------
# Documentation
# ---------------------------------

.PHONY: docs
docs:
	uv run --group docs mkdocs build --strict

.PHONY: docs-serve
docs-serve:
	uv run --group docs mkdocs serve
