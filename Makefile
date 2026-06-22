PYTHON ?= python3
VENV ?= .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

.PHONY: install api worker web test seed regression

install:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install -e "services/api[dev,ml]"
	pnpm install

api:
	cd services/api && ../../$(PY) -m uvicorn evalforge.main:app --reload --host 0.0.0.0 --port 8000

worker:
	cd services/api && ../../$(VENV)/bin/rq worker evalforge

web:
	pnpm --filter @evalforge/web dev

test:
	cd services/api && ../../$(PY) -m pytest ../../tests/api
	pnpm --filter @evalforge/web test

seed:
	cd services/api && ../../$(PY) -m evalforge.cli seed --dataset ../../data/seed/evaluation_examples.jsonl

regression:
	cd services/api && ../../$(PY) -m evalforge.cli regression --config ../../ci-regression.yml
