PYTHON ?= D:/A/python.exe
PIP ?= D:/A/Scripts/pip.exe
NPM ?= npm.cmd

.PHONY: install db ingest dev-backend dev-frontend test lint format

install:
	$(PIP) install -r backend/requirements.txt
	cd frontend && $(NPM) install

db:
	docker compose up -d mysql

ingest:
	cd backend && set PYTHONPATH=.&& $(PYTHON) -m app.ingestion.cli ingest

dev-backend:
	$(PYTHON) -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000

dev-frontend:
	cd frontend && $(NPM) run dev

test:
	cd backend && set PYTHONPATH=.&& $(PYTHON) -m pytest
	cd frontend && $(NPM) run test

lint:
	cd backend && $(PYTHON) -m ruff check app tests && $(PYTHON) -m mypy app
	cd frontend && $(NPM) run lint

format:
	cd backend && $(PYTHON) -m black app tests && $(PYTHON) -m ruff check app tests --fix
	cd frontend && $(NPM) run format
