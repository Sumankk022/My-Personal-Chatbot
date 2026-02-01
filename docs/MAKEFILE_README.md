# 🔨 Makefile - Complete Guide

Your Search Assistant now has a professional **Makefile** for easy command management!

---

## What is a Makefile?

A Makefile lets you run complex commands with simple shortcuts:

```bash
# Instead of typing this:
source .venv/bin/activate && python server.py

# You can just type this:
make backend
```

---

## 🚀 Quick Start with Make

### Step 1: Install Everything
```bash
make install
```

This installs:
- ✅ Python virtual environment
- ✅ All Python packages (FastAPI, Uvicorn, LangChain, etc.)
- ✅ All Node.js packages (React, Vite, Axios, etc.)

**Takes about 2-3 minutes on first run**

### Step 2: Start Backend (Terminal 1)
```bash
make backend
```

You should see:
```
INFO: Uvicorn running on http://0.0.0.0:8000
INFO: Application startup complete.
```

### Step 3: Start Frontend (Terminal 2)
```bash
make frontend
```

You should see:
```
➜ Local: http://localhost:5173/
```

### Step 4: Open in Browser
```
http://localhost:5173
```

**Done!** Your app is running! 🎉

---

## 📋 All Available Commands

### Display Help

```bash
make              # Show all commands
make help         # Show detailed help
make quick-start  # Show quick start guide
```

### Installation

```bash
make install              # Install everything
make install-backend      # Install Python only
make install-frontend     # Install Node.js only
make setup                # Same as install
```

### Running

```bash
make backend      # Start backend server (port 8000)
make frontend     # Start frontend dev server (port 5173)
make run          # Start both (requires 2 terminals)
```

### Checking Status

```bash
make health       # Check if servers are running
make api-docs     # Open API documentation
make api-test     # Send test request to API
```

### Development

```bash
make lint         # Run ESLint
make format       # Format code
make test         # Run tests
```

### Cleanup

```bash
make clean        # Clean caches (safe)
make clean-all    # Remove venv & node_modules (⚠️ warning!)
make stop         # Stop running servers
make reset        # Complete reset
```

---

## 📊 Common Scenarios

### Scenario 1: First Time Setup

```bash
# Install everything (once)
make install

# Terminal 1
make backend

# Terminal 2
make frontend

# Browser
http://localhost:5173
```

### Scenario 2: Daily Development

```bash
# Already installed, just run:
make backend      # Terminal 1
make frontend     # Terminal 2

# Check anytime:
make health

# Test API:
make api-test
```

### Scenario 3: Fresh Start

```bash
# Clean everything
make clean-all

# Fresh install
make install

# Start servers
make backend      # Terminal 1
make frontend     # Terminal 2
```

### Scenario 4: Troubleshoot

```bash
# Check what's running
make health

# Stop everything
make stop

# Clean caches
make clean

# Restart
make backend
make frontend
```

---

## 🎯 Workflow by Use Case

### I want to...

**Start developing**
```bash
make backend && make frontend
```

**Check if servers are running**
```bash
make health
```

**Test the API**
```bash
make api-test
```

**See API documentation**
```bash
make api-docs
```

**Clean up my project**
```bash
make clean
```

**Start completely fresh**
```bash
make clean-all && make install
```

**Stop everything**
```bash
make stop
```

---

## 📁 Files Created

```
MyPersonalChatbot/
├── Makefile                    ✨ NEW - Command runner
├── MAKEFILE_GUIDE.md           ✨ NEW - Detailed guide
├── MAKEFILE_CHEATSHEET.txt     ✨ NEW - Quick reference
└── MAKEFILE_README.md          ✨ NEW - This file
```

---

## 🔧 What Each Command Does

### `make install`
1. Creates virtual environment (if needed)
2. Installs Python packages
3. Installs Node.js packages
4. Prints success message

### `make backend`
1. Checks virtual environment exists
2. Activates it
3. Runs: `python server.py`
4. Backend starts on port 8000

### `make frontend`
1. Checks node_modules exists
2. Runs: `npm run dev`
3. Frontend starts on port 5173
4. Enables auto-reload (Vite HMR)

### `make health`
1. Checks backend health at `/health`
2. Checks frontend accessibility
3. Shows colored status indicators

### `make clean`
1. Removes Python `__pycache__`
2. Removes `.pyc` files
3. Clears Vite cache
4. Safe to run anytime

### `make clean-all`
1. Removes virtual environment
2. Removes node_modules
3. Removes build artifacts
4. ⚠️ Requires reinstall after

---

## 🚨 Troubleshooting

### "make: command not found"

**Problem:** Make isn't installed

**Solution:**
```bash
# macOS
brew install make

# Linux
sudo apt-get install make

# Windows
choco install make
```

### Virtual environment not found

**Problem:** `.venv` directory missing

**Solution:**
```bash
make install
```

### Node modules not found

**Problem:** `frontend/node_modules` missing

**Solution:**
```bash
make install-frontend
```

### Servers already running

**Problem:** Address already in use

**Solution:**
```bash
make stop
make backend    # Start fresh
```

### Need a clean start

**Problem:** Things are broken

**Solution:**
```bash
make clean-all
make install
make backend
make frontend
```

---

## 💡 Pro Tips

### 1. Use Shell Aliases
```bash
# Add to ~/.zshrc or ~/.bashrc
alias mb="make backend"
alias mf="make frontend"
alias mh="make health"

# Then use:
mb      # Start backend
mf      # Start frontend
mh      # Check health
```

### 2. Run in Background
```bash
make backend &
make frontend &
make health
```

### 3. Use Multiple Tabs
```bash
# Tab 1: make backend
# Tab 2: make frontend
# Tab 3: make health && make api-test
```

### 4. Check Health Regularly
```bash
# Anytime check status
make health
```

### 5. Test API Quickly
```bash
# Send test message
make api-test
```

---

## 🔗 Ports & URLs

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Health Check | http://localhost:8000/health |
| Swagger Docs | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

---

## 📚 Documentation Files

- **MAKEFILE_GUIDE.md** - Detailed guide (read this for everything)
- **MAKEFILE_CHEATSHEET.txt** - Print-friendly quick reference
- **MAKEFILE_README.md** - This file
- **QUICK_START.md** - 2-minute setup guide
- **SETUP.md** - Complete installation guide
- **COMMANDS.md** - Manual command reference

---

## ✨ Why Use Make?

| Benefit | Example |
|---------|---------|
| **Shorter commands** | `make backend` vs `source .venv/bin/activate && python server.py` |
| **Less typing** | One command instead of multiple steps |
| **Easy documentation** | Commands are self-documenting |
| **Consistency** | Everyone runs same command |
| **Error checking** | Makefile checks prerequisites |
| **Automation** | Scripts can use make commands |

---

## 🎓 Learning More

To understand the Makefile better:

```bash
# View the actual Makefile
cat Makefile

# See what a command does
grep "backend:" Makefile -A 5

# Or just ask for help
make help
```

---

## 🎊 You're All Set!

The Makefile makes everything much easier. Now you can:

✅ Install with: `make install`
✅ Run with: `make backend` + `make frontend`
✅ Check status: `make health`
✅ Clean up: `make clean`

**That's it!** 🚀

---

## Next Steps

1. **Install:** `make install`
2. **Read:** `MAKEFILE_CHEATSHEET.txt` (quick reference)
3. **Run:** `make backend` and `make frontend`
4. **Visit:** http://localhost:5173
5. **Enjoy!** 🎉

---

## Questions?

- See **MAKEFILE_GUIDE.md** for detailed documentation
- See **MAKEFILE_CHEATSHEET.txt** for quick reference
- Run `make help` anytime

Happy coding! 🚀
