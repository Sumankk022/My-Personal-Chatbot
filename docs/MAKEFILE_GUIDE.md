# 🔨 Makefile Guide

The Makefile provides quick commands to manage your Search Assistant application.

## Quick Start

Show all available commands:
```bash
make
```

Or see the quick start guide:
```bash
make quick-start
```

---

## Installation & Setup

### First Time Setup (One Command!)

```bash
make install
```

This installs:
- ✅ Python virtual environment
- ✅ Python dependencies (FastAPI, Uvicorn, etc.)
- ✅ Node.js dependencies (React, Vite, etc.)

### Install Individual Components

```bash
# Backend only
make install-backend

# Frontend only
make install-frontend
```

### Complete Setup Alias
```bash
make setup
```

---

## Running the Application

### Option 1: Run Both Servers (Recommended)

**Terminal 1:**
```bash
make backend
```

**Terminal 2:**
```bash
make frontend
```

**Browser:**
```
http://localhost:5173
```

### Option 2: Run Backend and Frontend Together (Advanced)

```bash
make run
```

⚠️ Note: This requires two terminal windows open or background processes.

### Run Only Backend
```bash
make backend
```
Backend runs on: http://localhost:8000

### Run Only Frontend
```bash
make frontend
```
Frontend runs on: http://localhost:5173

---

## Checking Server Status

### Health Check
```bash
make health
```

Shows:
- ✅ Backend status (http://localhost:8000/health)
- ✅ Frontend status (http://localhost:5173)

Example output:
```
Backend: ✅ Running
Frontend: ✅ Running
```

### API Documentation
```bash
make api-docs
```

Opens interactive API docs in your browser:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Test API
```bash
make api-test
```

Sends a test message to the API and shows the response.

---

## Development Commands

### Code Quality

```bash
# Lint frontend code
make lint

# Format code
make format
```

### Run Tests
```bash
make test
```

---

## Cleanup & Maintenance

### Clean Caches
```bash
make clean
```

Removes:
- Python `__pycache__` directories
- Python `.pyc` files
- Vite build cache

### Complete Cleanup ⚠️
```bash
make clean-all
```

Removes:
- Virtual environment (.venv)
- Node modules (frontend/node_modules)
- Build artifacts (frontend/dist)

Then reinstall with: `make install`

### Reset Everything
```bash
make reset
```

Completely removes and resets the project.

### Stop Running Servers
```bash
make stop
```

Stops:
- Backend server
- Frontend dev server

---

## Common Workflows

### Workflow 1: Quick Start
```bash
make install      # One time
make backend      # Terminal 1
make frontend     # Terminal 2
# Open browser: http://localhost:5173
```

### Workflow 2: Full Fresh Setup
```bash
make reset        # Clean everything
make install      # Install fresh
make backend      # Terminal 1
make frontend     # Terminal 2
```

### Workflow 3: Development Loop
```bash
# Initial setup
make install      # One time

# Daily development
make backend      # Terminal 1
make frontend     # Terminal 2
# Edit code - auto reload happens
make health       # Check status anytime
make api-test     # Test API
```

### Workflow 4: Testing Backend Only
```bash
make install-backend
make backend
curl http://localhost:8000/health
make api-test
```

---

## Available Commands Summary

| Command | Purpose |
|---------|---------|
| `make` | Show help |
| `make help` | Show detailed help |
| `make quick-start` | Show quick start guide |
| `make init` | Alias for setup |
| | |
| **Installation** | |
| `make install` | Install all dependencies |
| `make install-backend` | Install Python only |
| `make install-frontend` | Install Node.js only |
| `make setup` | Complete setup |
| | |
| **Running** | |
| `make run` | Run both servers |
| `make backend` | Run backend only |
| `make frontend` | Run frontend only |
| | |
| **Utilities** | |
| `make health` | Check server status |
| `make api-docs` | Open API documentation |
| `make api-test` | Test API endpoint |
| `make stop` | Stop all servers |
| | |
| **Development** | |
| `make lint` | Lint frontend code |
| `make format` | Format code |
| `make test` | Run tests |
| | |
| **Cleanup** | |
| `make clean` | Clean caches |
| `make clean-all` | Remove venv & node_modules |
| `make reset` | Complete reset |

---

## Tips & Tricks

### 1. Use Shell Aliases
Make commands even shorter:
```bash
alias mb="make backend"
alias mf="make frontend"
alias mh="make health"

# Then just:
mb    # Start backend
mf    # Start frontend
mh    # Check health
```

### 2. Run in Background
Start backend in background:
```bash
make backend &
make frontend &
make health
```

### 3. Use Multiple Tabs
```bash
# Tab 1
make backend

# Tab 2
make frontend

# Tab 3
make health
make api-test
```

### 4. Watch Files
Frontend auto-reloads when you save (Vite HMR), but backend requires restart:
```bash
# Edit server.py, then:
make stop
make backend
```

### 5. Check Logs
Frontend logs appear in the terminal where `make frontend` runs.
Backend logs appear in the terminal where `make backend` runs.

---

## Troubleshooting

### Command not found: `make`
Install make:
```bash
# macOS
brew install make

# Linux
sudo apt-get install make

# Windows
choco install make
```

### Virtual environment not found
```bash
make install
# or just
make install-backend
```

### Node modules not found
```bash
make install-frontend
# or
make install
```

### Servers already running
```bash
make stop
# Then start again
make backend
```

### Permission denied
```bash
# Try with sudo (not recommended, but works)
sudo make <command>

# Better: Fix permissions
chmod +x .venv/bin/*
```

---

## Advanced Usage

### Custom Ports
Edit the Makefile variables at the top:
```makefile
BACKEND_PORT := 8001  # Change from 8000
FRONTEND_PORT := 5174  # Change from 5173
```

### Environment Variables
Add to your shell profile:
```bash
export PYTHONPATH="${PWD}"
export BACKEND_PORT=8000
export FRONTEND_PORT=5173
```

---

## What Each Make Command Does

### `make install`
1. Checks if .venv exists, creates if needed
2. Upgrades pip
3. Installs Python requirements
4. Installs Node.js packages
5. Prints success message

### `make backend`
1. Checks virtual environment exists
2. Runs `python server.py`
3. Server starts on port 8000

### `make frontend`
1. Checks Node modules exist
2. Runs `npm run dev`
3. Dev server starts on port 5173

### `make health`
1. Curls `/health` endpoint on backend
2. Checks frontend accessibility
3. Shows colored status (✅ or ❌)

### `make clean`
1. Removes Python cache directories
2. Removes `.pyc` files
3. Clears Vite cache

---

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Virtual environment not found |
| 2 | Node modules not found |

---

## See Also

- **QUICK_START.md** - 2-minute setup guide
- **SETUP.md** - Complete setup instructions
- **COMMANDS.md** - Manual command reference
- **README.md** - Project overview

---

## Questions?

If `make` commands aren't working:

1. Check **COMMANDS.md** for manual commands
2. See **QUICK_START.md** for step-by-step setup
3. Read **SETUP.md** for troubleshooting

Enjoy! 🚀
