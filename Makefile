.PHONY: help venv install install-pip lint lint-imports format test run clean

PYTHON := python3
VENV := .venv
PRECOMMIT := $(VENV)/bin/pre-commit
PYTEST := $(VENV)/bin/pytest
RUFF := $(VENV)/bin/ruff
BLACK := $(VENV)/bin/black
ISORT := $(VENV)/bin/isort
LINT_IMPORTS := $(VENV)/bin/lint-imports

help:
	@echo "Доступные команды:"
	@echo "  make install       — установить зависимости через uv (рекомендуется)"
	@echo "  make install-pip   — установить зависимости через venv+pip (fallback)"
	@echo "  make lint          — запустить ruff"
	@echo "  make lint-imports  — запустить import-linter"
	@echo "  make format        — black + isort"
	@echo "  make test          — pytest"
	@echo "  make run           — запуск nu.main"
	@echo "  make clean         — удалить кэши и venv"

install:
	@command -v uv >/dev/null 2>&1 || (echo "uv not found. Install it or use 'make install-pip'."; exit 1)
	uv venv
	uv pip install -r requirements-dev.txt
	$(PRECOMMIT) install

install-pip:
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements-dev.txt
	$(PRECOMMIT) install

lint:
	$(RUFF) check nu tau

lint-imports:
	$(LINT_IMPORTS)

format:
	$(BLACK) nu tau
	$(ISORT) nu tau

test:
	$(PYTEST)

run:
	$(VENV)/bin/python -m nu.main

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf $(VENV)
	rm -rf .import_linter_cache
