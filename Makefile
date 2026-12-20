.PHONY: setup test lint fetch outputs security all
PY ?= python3
VENV := .venv

setup:
	$(PY) -m venv $(VENV)
	$(VENV)/bin/pip install -q -r requirements-dev.txt

test: setup
	$(VENV)/bin/python -m pytest -q

lint: setup
	$(VENV)/bin/ruff check .

# Download the data (only if data/raw is empty) and check it against the stored checksums
fetch: setup
	$(VENV)/bin/python scripts/fetch_data.py

outputs: setup
	PYTHONPATH=src $(VENV)/bin/python -m nhanes_design.run

security:
	scripts/check_authors.sh
	gitleaks detect --source . --log-opts="--all" --redact --config .gitleaks.toml

all: lint test security
