.PHONY: demo demo-data up prod test build

demo:
	bash scripts/run-demo.sh

demo-data:
	cd backend && .venv/bin/python cli.py run

up:
	docker compose up --build

prod:
	docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build -d

test:
	cd backend && .venv/bin/python -m unittest discover -s tests
	cd frontend && npm run build
	cd frontend && npm run typecheck

build:
	cd frontend && npm run build
