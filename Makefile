.PHONY: dev backend frontend setup db-init test lint clean

# ── Development ──────────────────────────────────────────────────────

dev: ## Start backend and frontend concurrently
	@echo "🚀 Starting Equity Intelligence App..."
	@make backend & make frontend & wait

backend: ## Start backend only
	@echo "🐍 Starting FastAPI backend on :8000..."
	cd backend && python3 -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

frontend: ## Start frontend only
	@echo "⚛️  Starting React frontend on :5173..."
	cd frontend && npm run dev -- --host 0.0.0.0

# ── Setup ────────────────────────────────────────────────────────────

setup: setup-env setup-backend setup-frontend db-init ## Full project setup
	@echo "✅ Setup complete! Run 'make dev' to start."

setup-env: ## Create .env from template if not exists
	@test -f .env || cp .env.example .env
	@echo "📋 .env ready (edit with your API keys)"

setup-backend: ## Install Python dependencies
	@echo "📦 Installing backend dependencies..."
	cd backend && pip3 install -r requirements.txt

setup-frontend: ## Install Node dependencies
	@echo "📦 Installing frontend dependencies..."
	cd frontend && npm install

# ── Database ─────────────────────────────────────────────────────────

db-init: ## Initialize SQLite database
	@echo "🗃️  Initializing database..."
	@mkdir -p data
	cd backend && python3 -c "from app.db.session import init_db; init_db()"
	@echo "✅ Database initialized at data/equity_intel.db"

db-seed: ## Seed database with demo data
	@echo "🌱 Seeding demo data..."
	cd backend && python3 -c "from app.db.seed import seed_all; seed_all()"
	@echo "✅ Demo data seeded"

db-reset: ## Reset and reseed database
	@rm -f data/equity_intel.db
	@make db-init
	@make db-seed

# ── Quality ──────────────────────────────────────────────────────────

test: ## Run all tests
	@echo "🧪 Running backend tests..."
	cd backend && python3 -m pytest -v
	@echo "🧪 Running frontend tests..."
	cd frontend && npm test -- --run 2>/dev/null || true

lint: ## Lint code
	@echo "🔍 Linting backend..."
	cd backend && python3 -m ruff check . 2>/dev/null || true
	@echo "🔍 Linting frontend..."
	cd frontend && npx eslint src/ 2>/dev/null || true

# ── Utilities ────────────────────────────────────────────────────────

clean: ## Clean build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf frontend/dist backend/*.egg-info

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'
