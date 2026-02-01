.PHONY: help install install-backend install-frontend setup run backend frontend stop clean clean-all lint format test docs health api-docs

# Default target
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[1;33m
RED := \033[0;31m
NC := \033[0m # No Color

# Variables
BACKEND_PORT := 8000
FRONTEND_PORT := 5173
PYTHON := python3
VENV_DIR := .venv
VENV_BIN := $(VENV_DIR)/bin

help: ## Show this help message
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  Search Assistant - Command Reference                      ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(GREEN)Installation & Setup:$(NC)"
	@echo "  $(YELLOW)make install$(NC)              Install all dependencies (backend + frontend)"
	@echo "  $(YELLOW)make install-backend$(NC)      Install Python dependencies only"
	@echo "  $(YELLOW)make install-frontend$(NC)     Install Node dependencies only"
	@echo "  $(YELLOW)make setup$(NC)                Setup everything (install + create venv)"
	@echo ""
	@echo "$(GREEN)Running the Application:$(NC)"
	@echo "  $(YELLOW)make run$(NC)                  Run backend AND frontend together (recommended)"
	@echo "  $(YELLOW)make backend$(NC)              Run backend server only (port $(BACKEND_PORT))"
	@echo "  $(YELLOW)make frontend$(NC)             Run frontend dev server only (port $(FRONTEND_PORT))"
	@echo ""
	@echo "$(GREEN)Development:$(NC)"
	@echo "  $(YELLOW)make lint$(NC)                 Run ESLint on frontend"
	@echo "  $(YELLOW)make format$(NC)               Format code (prettier)"
	@echo "  $(YELLOW)make test$(NC)                 Run tests"
	@echo ""
	@echo "$(GREEN)Utilities:$(NC)"
	@echo "  $(YELLOW)make health$(NC)               Check if servers are running"
	@echo "  $(YELLOW)make api-docs$(NC)             Open API documentation"
	@echo "  $(YELLOW)make stop$(NC)                 Stop running servers"
	@echo "  $(YELLOW)make clean$(NC)                Clean Python/Node caches"
	@echo "  $(YELLOW)make clean-all$(NC)            Complete cleanup (⚠️  removes venv & node_modules)"
	@echo ""
	@echo "$(GREEN)Examples:$(NC)"
	@echo "  $(YELLOW)make setup && make run$(NC)    Complete setup and run everything"
	@echo "  $(YELLOW)make install && make backend$(NC)  Install deps and run backend only"
	@echo ""

# ─────────────────────────────────────────────────────────────────
# INSTALLATION TARGETS
# ─────────────────────────────────────────────────────────────────

install: install-backend install-frontend ## Install all dependencies
	@echo "$(GREEN)✅ All dependencies installed!$(NC)"

install-backend: ## Install Python dependencies
	@echo "$(BLUE)Installing Python dependencies...$(NC)"
	@if [ ! -d "$(VENV_DIR)" ]; then \
		echo "$(YELLOW)Creating virtual environment...$(NC)"; \
		$(PYTHON) -m venv $(VENV_DIR); \
	fi
	@$(VENV_BIN)/pip install --upgrade pip --quiet
	@$(VENV_BIN)/pip install -r requirements.txt --quiet
	@echo "$(GREEN)✅ Python dependencies installed!$(NC)"

install-frontend: ## Install Node dependencies
	@echo "$(BLUE)Installing Node dependencies...$(NC)"
	@cd frontend && npm install --silent
	@echo "$(GREEN)✅ Node dependencies installed!$(NC)"

setup: install ## Complete setup (alias for install)
	@echo "$(GREEN)✅ Setup complete! Run 'make run' to start the application.$(NC)"

# ─────────────────────────────────────────────────────────────────
# RUNNING TARGETS
# ─────────────────────────────────────────────────────────────────

run: backend-check frontend-check ## Run backend and frontend together
	@echo "$(BLUE)════════════════════════════════════════════════════════════$(NC)"
	@echo "$(GREEN)🚀 Starting Search Assistant...$(NC)"
	@echo "$(BLUE)════════════════════════════════════════════════════════════$(NC)"
	@echo ""
	@echo "$(YELLOW)📝 Note: You need 2 terminals or use these alternatives:$(NC)"
	@echo "  • Open terminal 2 and run: $(YELLOW)make frontend$(NC)"
	@echo "  • Or run in background: $(YELLOW)make backend &$(NC)"
	@echo ""
	@echo "$(GREEN)Backend:$(NC) http://localhost:$(BACKEND_PORT)"
	@echo "$(GREEN)Frontend:$(NC) http://localhost:$(FRONTEND_PORT)"
	@echo ""
	@echo "$(BLUE)Starting backend on port $(BACKEND_PORT)...$(NC)"
	@echo ""
	@$(VENV_BIN)/python server.py

backend: backend-check ## Run backend server only
	@echo "$(BLUE)════════════════════════════════════════════════════════════$(NC)"
	@echo "$(GREEN)Starting Backend Server$(NC)"
	@echo "$(BLUE)════════════════════════════════════════════════════════════$(NC)"
	@echo ""
	@echo "$(GREEN)✨ Backend running on:$(NC) http://localhost:$(BACKEND_PORT)"
	@echo "$(GREEN)📚 API Docs:$(NC) http://localhost:$(BACKEND_PORT)/docs"
	@echo ""
	@echo "$(YELLOW)Press Ctrl+C to stop$(NC)"
	@echo ""
	@$(VENV_BIN)/python server.py

frontend: frontend-check ## Run frontend dev server only
	@echo "$(BLUE)════════════════════════════════════════════════════════════$(NC)"
	@echo "$(GREEN)Starting Frontend Dev Server$(NC)"
	@echo "$(BLUE)════════════════════════════════════════════════════════════$(NC)"
	@echo ""
	@echo "$(GREEN)✨ Frontend running on:$(NC) http://localhost:$(FRONTEND_PORT)"
	@echo ""
	@echo "$(YELLOW)Press Ctrl+C to stop$(NC)"
	@echo ""
	@cd frontend && npm run dev

# ─────────────────────────────────────────────────────────────────
# DEVELOPMENT TARGETS
# ─────────────────────────────────────────────────────────────────

lint: ## Run ESLint on frontend code
	@echo "$(BLUE)Running linter...$(NC)"
	@cd frontend && npm run lint 2>/dev/null || echo "$(RED)❌ Linter not configured$(NC)"

format: ## Format code with prettier
	@echo "$(BLUE)Formatting code...$(NC)"
	@cd frontend && npm run format 2>/dev/null || echo "$(YELLOW)⚠️  Prettier not configured$(NC)"

test: ## Run tests
	@echo "$(BLUE)Running tests...$(NC)"
	@echo "$(YELLOW)Tests not configured yet$(NC)"

# ─────────────────────────────────────────────────────────────────
# UTILITY TARGETS
# ─────────────────────────────────────────────────────────────────

health: ## Check if servers are running
	@echo "$(BLUE)Checking server health...$(NC)"
	@echo ""
	@echo "$(YELLOW)Backend (http://localhost:$(BACKEND_PORT)):$(NC)"
	@curl -s http://localhost:$(BACKEND_PORT)/health | jq . 2>/dev/null && echo "$(GREEN)✅ Running$(NC)" || echo "$(RED)❌ Not running$(NC)"
	@echo ""
	@echo "$(YELLOW)Frontend (http://localhost:$(FRONTEND_PORT)):$(NC)"
	@curl -s http://localhost:$(FRONTEND_PORT) > /dev/null 2>&1 && echo "$(GREEN)✅ Running$(NC)" || echo "$(RED)❌ Not running$(NC)"
	@echo ""

api-docs: ## Open API documentation in browser
	@echo "$(BLUE)Opening API documentation...$(NC)"
	@open http://localhost:$(BACKEND_PORT)/docs || echo "$(YELLOW)Visit: http://localhost:$(BACKEND_PORT)/docs$(NC)"

api-test: ## Test API with sample request
	@echo "$(BLUE)Testing API endpoint...$(NC)"
	@curl -X POST http://localhost:$(BACKEND_PORT)/chat \
		-H "Content-Type: application/json" \
		-d '{"content":"Hello, what is Python?"}' | jq .
	@echo ""

logs-backend: ## View backend logs (requires backend running in another terminal)
	@echo "$(BLUE)Backend is running. Check the other terminal for logs.$(NC)"

# ─────────────────────────────────────────────────────────────────
# CLEANUP TARGETS
# ─────────────────────────────────────────────────────────────────

stop: ## Stop running servers (works if run in background)
	@echo "$(BLUE)Stopping servers...$(NC)"
	@pkill -f "python server.py" && echo "$(GREEN)✅ Backend stopped$(NC)" || echo "$(YELLOW)Backend not running$(NC)"
	@pkill -f "npm run dev" && echo "$(GREEN)✅ Frontend stopped$(NC)" || echo "$(YELLOW)Frontend not running$(NC)"
	@echo ""

clean: ## Clean Python and Node caches
	@echo "$(BLUE)Cleaning caches...$(NC)"
	@find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@cd frontend && rm -rf .vite 2>/dev/null || true
	@echo "$(GREEN)✅ Caches cleaned!$(NC)"

clean-all: clean ## Complete cleanup (removes venv and node_modules)
	@echo "$(BLUE)Performing complete cleanup...$(NC)"
	@echo "$(YELLOW)⚠️  This will remove:$(NC)"
	@echo "   • Virtual environment (.venv)"
	@echo "   • Node modules (frontend/node_modules)"
	@echo "   • Build artifacts"
	@echo ""
	@read -p "Continue? (y/n) " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		rm -rf $(VENV_DIR); \
		rm -rf frontend/node_modules; \
		rm -rf frontend/dist; \
		echo "$(GREEN)✅ Cleanup complete!$(NC)"; \
	else \
		echo "$(YELLOW)Cleanup cancelled$(NC)"; \
	fi

reset: clean-all ## Reset everything and start fresh
	@echo "$(GREEN)✅ Ready to start fresh! Run 'make setup' to initialize.$(NC)"

# ─────────────────────────────────────────────────────────────────
# HELPER TARGETS (not shown in help)
# ─────────────────────────────────────────────────────────────────

backend-check:
	@if [ ! -d "$(VENV_DIR)" ]; then \
		echo "$(RED)❌ Virtual environment not found!$(NC)"; \
		echo "$(YELLOW)Run: make install$(NC)"; \
		exit 1; \
	fi

frontend-check:
	@if [ ! -d "frontend/node_modules" ]; then \
		echo "$(RED)❌ Node modules not found!$(NC)"; \
		echo "$(YELLOW)Run: make install-frontend$(NC)"; \
		exit 1; \
	fi

# ─────────────────────────────────────────────────────────────────
# QUICK START (for convenience)
# ─────────────────────────────────────────────────────────────────

.PHONY: quick-start init

init: setup ## Alias for setup
	@echo "$(GREEN)✅ Initialization complete!$(NC)"
	@echo "$(BLUE)Next steps:$(NC)"
	@echo "  1. Terminal 1: $(YELLOW)make backend$(NC)"
	@echo "  2. Terminal 2: $(YELLOW)make frontend$(NC)"
	@echo "  3. Browser:   $(YELLOW)http://localhost:$(FRONTEND_PORT)$(NC)"

quick-start: ## Quick start guide
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  Quick Start Guide                                         ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(GREEN)Step 1: Install dependencies (first time only)$(NC)"
	@echo "  $(YELLOW)make install$(NC)"
	@echo ""
	@echo "$(GREEN)Step 2: Start the backend (Terminal 1)$(NC)"
	@echo "  $(YELLOW)make backend$(NC)"
	@echo ""
	@echo "$(GREEN)Step 3: Start the frontend (Terminal 2)$(NC)"
	@echo "  $(YELLOW)make frontend$(NC)"
	@echo ""
	@echo "$(GREEN)Step 4: Open in browser$(NC)"
	@echo "  $(YELLOW)http://localhost:$(FRONTEND_PORT)$(NC)"
	@echo ""
	@echo "$(BLUE)Available commands:$(NC)"
	@echo "  $(YELLOW)make$(NC)           Show all commands"
	@echo "  $(YELLOW)make run$(NC)       Run backend and frontend (requires 2 terminals)"
	@echo "  $(YELLOW)make health$(NC)    Check if servers are running"
	@echo "  $(YELLOW)make stop$(NC)      Stop running servers"
	@echo ""
