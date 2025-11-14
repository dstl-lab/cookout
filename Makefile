.PHONY: help backend frontend dev clean

TODAY := $(shell date +"%m-%d")

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'

backend: ## Start the backend server
	@echo "Installing backend dependencies with uv..."
	@cd backend && uv sync
	@echo "Starting backend server on http://localhost:8000"
	@cd backend && uv run python main.py

frontend: ## Start the frontend dev server
	@echo "Checking frontend dependencies..."
	@cd frontend && [ -d node_modules ] || npm install
	@echo "Starting frontend server..."
	@cd frontend && npm run dev

dev: backend frontend ## Start both backend and frontend in the same terminal
