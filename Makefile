.PHONY: help install venv lint lint-imports format test run clean

PYTHON := python3
VENV := .venv
PIP := $(VENV)/bin/pip
PY := $(VENV)/bin/python
PRECOMMIT := $(VENV)/bin/pre-commit

help:
	@echo "Доступные команды:"
	@echo "  make venv      — создать виртуальное окружение"
	@echo "  make install   — установить dev-зависимости"
	@echo "  make lint      — запустить линтеры (ruff)"
	@echo "  make format    — форматировать код (black + isort)"
	@echo "  make test      — запустить тесты (pytest)"
	@echo "  make run       — запустить nu/main.py"
	@echo "  make clean     — удалить кэш и venv"

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements-dev.txt
	$(PRECOMMIT) install

lint:
	$(VENV)/bin/ruff check nu tau

lint-imports:
	$(VENV)/bin/lint-imports

format:
	$(VENV)/bin/black nu tau
	$(VENV)/bin/isort nu tau

test:
	$(VENV)/bin/pytest

run:
	$(PY) -m nu.main

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	rm -rf $(VENV)
