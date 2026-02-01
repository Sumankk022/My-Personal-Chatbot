# Quick Start Guide

## 🚀 Get Started in 2 Minutes

### Step 1: Start the Backend (Terminal 1)

```bash
cd /Users/sumankk/Desktop/MyProject/MyPersonalChatbot

# Activate virtual environment
source .venv/bin/activate

# Start the API server
python server.py
```

Wait for this message:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Step 2: Start the Frontend (Terminal 2)

```bash
cd /Users/sumankk/Desktop/MyProject/MyPersonalChatbot/frontend

# Install dependencies (first time only)
npm install

# Start the dev server
npm run dev
```

You'll see:
```
➜  Local:   http://localhost:5173/
```

### Step 3: Open in Browser

Go to: **http://localhost:5173**

That's it! 🎉

---

## 💬 Start Chatting

Try these example queries:
- "What is Python?"
- "How to install Node.js"
- "Latest AI news 2026"
- "React vs Vue"
- "How to fix npm errors"

---

## 🛑 Stop the Servers

- Backend: Press `Ctrl+C` in Terminal 1
- Frontend: Press `Ctrl+C` in Terminal 2

---

## ⚡ Key Features

✅ **Real-time Web Search** - Automatically searches for current information
✅ **Persistent History** - Your conversations are saved
✅ **Fast Responses** - Optimized for speed
✅ **Clean UI** - Beautiful, responsive design
✅ **Search Badge** - Shows when web search was used

---

## 🔧 Troubleshooting

### Backend won't start
```bash
# Make sure pip has all dependencies
source .venv/bin/activate
pip install -r requirements.txt

# Check if port 8000 is in use
lsof -i :8000
```

### Frontend won't start
```bash
# Clear node_modules and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Can't connect backend to frontend
- Check backend is running on `http://localhost:8000`
- Check frontend is running on `http://localhost:5173`
- Open browser DevTools (F12) to see errors

---

## 📁 File Structure

```
MyPersonalChatbot/
├── server.py              ← Backend (FastAPI)
├── main.py               ← CLI version
├── requirements.txt
└── frontend/             ← React app
    ├── src/
    │   ├── App.jsx       ← Main component
    │   ├── components/   ← Chat UI parts
    │   └── api.js        ← API calls
    ├── package.json
    └── vite.config.js
```

---

## 🌐 API Reference

**Base URL:** `http://localhost:8000`

### Send a Message
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"content":"What is Python?"}'
```

### Get History
```bash
curl http://localhost:8000/history
```

### Clear History
```bash
curl -X POST http://localhost:8000/clear
```

### API Docs (Interactive)
Visit: `http://localhost:8000/docs`

---

## ✨ Next Steps

- Customize colors in `frontend/src/index.css`
- Add new chat features in `frontend/src/components/`
- Modify backend behavior in `server.py`
- Deploy to cloud (see SETUP.md for details)

---

## 📚 Full Documentation

See **SETUP.md** for complete installation, troubleshooting, and deployment info.
