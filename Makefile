# Simple helpers for local development

.PHONY: help install test format lint

help:
	@echo "Common targets:"
	@echo "  make install   - install dependencies via poetry if available, else pip"
	@echo "  make test      - run tests"
	@echo "  make format    - run code formatters (black, isort) if available"
	@echo "  make lint      - run linters if available"

install:
	@if command -v poetry >/dev/null 2>&1; then \
		poetry install; \
	else \
		[ -f requirements.txt ] && pip install -r requirements.txt || echo "No requirements.txt"; \
	fi

test:
	@if command -v poetry >/dev/null 2>&1; then \
		poetry run pytest; \
	else \
		pytest; \
	fi

format:
	@if command -v black >/dev/null 2>&1; then black src tests; else echo "black not installed"; fi
	@if command -v isort >/dev/null 2>&1; then isort src tests; else echo "isort not installed"; fi

lint:
	@if command -v flake8 >/dev/null 2>&1; then flake8 src tests; else echo "flake8 not installed"; fi
