.PHONY: help setup-backend setup-frontend dev-backend dev-frontend test seed research docker-up docker-down

help:
	@echo "JanMitra AI — Developer Commands"
	@echo "  make setup-backend   Install Python backend dependencies"
	@echo "  make setup-frontend  Install Next.js frontend dependencies"
	@echo "  make seed            Initialize database and seed schemes + demo accounts"
	@echo "  make dev-backend     Run FastAPI dev server on :8000"
	@echo "  make dev-frontend    Run Next.js dev server on :3000"
	@echo "  make test            Run backend pytest suite"
	@echo "  make research        Run Model A / B / C evaluation benchmark"
	@echo "  make docker-up       Start full stack via Docker Compose"
	@echo "  make docker-down     Stop Docker Compose stack"

setup-backend:
	cd backend && python -m pip install -r requirements.txt

setup-frontend:
	cd frontend && npm install

seed:
	cd backend && python -m app.seed

dev-backend:
	cd backend && python -m uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

test:
	cd backend && python -m pytest -v

research:
	cd backend && python ../research/experiments/run_evaluation.py

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down
