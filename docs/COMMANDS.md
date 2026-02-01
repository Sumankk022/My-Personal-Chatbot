# Quick Commands Reference

## 🚀 Start Everything

### Terminal 1 - Backend
```bash
cd /Users/sumankk/Desktop/MyProject/MyPersonalChatbot
source .venv/bin/activate
python server.py
```

### Terminal 2 - Frontend
```bash
cd /Users/sumankk/Desktop/MyProject/MyPersonalChatbot/frontend
npm run dev
```

### Open Browser
```
http://localhost:5173
```

---

## 🔧 Backend Commands

```bash
# Navigate to project
cd /Users/sumankk/Desktop/MyProject/MyPersonalChatbot

# Activate virtual environment
source .venv/bin/activate

# Install/update dependencies
pip install -r requirements.txt

# Start server on port 8000
python server.py

# Run with custom port
python server.py --port 8001

# Check health
curl http://localhost:8000/health

# View API docs
open http://localhost:8000/docs
```

---

## 📦 Frontend Commands

```bash
# Navigate to frontend
cd /Users/sumankk/Desktop/MyProject/MyPersonalChatbot/frontend

# First-time setup
npm install

# Start dev server (port 5173)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Run linter
npm run lint

# Clean install (if issues)
rm -rf node_modules package-lock.json && npm install
```

---

## 🛑 Stop Everything

```bash
# Backend: Press Ctrl+C in Terminal 1
# Frontend: Press Ctrl+C in Terminal 2
```

---

## 🧹 Clean Up

```bash
# Clear conversation history
rm conversation_history.json

# Clear frontend node_modules
cd frontend && rm -rf node_modules && npm install

# Clear Python cache
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

---

## 🐛 Debugging

### Check backend is running
```bash
curl -X GET http://localhost:8000/health
```

### Check frontend is running
```bash
open http://localhost:5173
```

### View API documentation
```bash
open http://localhost:8000/docs
```

### Check ports in use
```bash
# Check port 8000
lsof -i :8000

# Check port 5173
lsof -i :5173

# Kill process on port
kill -9 <PID>
```

### View logs
```bash
# Frontend: Check browser DevTools (F12)
# Backend: Output visible in terminal

# Search for errors
grep -i "error" conversation_history.json
```

---

## 📊 File Locations

```
Backend
├── server.py              Main API
├── main.py               CLI version
├── requirements.txt      Dependencies
└── conversation_history.json  Chat data

Frontend
├── frontend/src/App.jsx       Main component
├── frontend/src/components/   UI components
├── frontend/package.json      Dependencies
└── frontend/vite.config.js    Build config
```

---

## 🔄 Development Workflow

1. **Start backend**
   ```bash
   python server.py
   ```

2. **Start frontend** (separate terminal)
   ```bash
   cd frontend && npm run dev
   ```

3. **Make changes**
   - Backend: Changes auto-reflect (restart needed)
   - Frontend: Auto-reload (Hot Module Replacement)

4. **Test API**
   ```bash
   curl -X POST http://localhost:8000/chat \
     -H "Content-Type: application/json" \
     -d '{"content":"Hello"}'
   ```

5. **View in browser**
   ```
   http://localhost:5173
   ```

---

## 📱 API Testing

### With curl
```bash
# Send message
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"content":"What is React?"}'

# Get history
curl http://localhost:8000/history

# Clear history
curl -X POST http://localhost:8000/clear
```

### With Python
```python
import requests
import json

API = "http://localhost:8000"

# Send message
response = requests.post(f"{API}/chat", json={"content": "Hello"})
print(response.json())

# Get history
response = requests.get(f"{API}/history")
print(json.dumps(response.json(), indent=2))
```

### With JavaScript/Node.js
```javascript
const API = "http://localhost:8000";

// Send message
fetch(`${API}/chat`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ content: "Hello" })
})
.then(r => r.json())
.then(data => console.log(data));

// Get history
fetch(`${API}/history`)
  .then(r => r.json())
  .then(data => console.log(data));
```

---

## 🚢 Production Build

```bash
# Frontend
cd frontend
npm run build
# Creates 'dist' folder with optimized build

# Backend
# Can be deployed with:
# - Docker
# - Heroku
# - AWS Lambda
# - Google Cloud Run
# - DigitalOcean
```

---

## 📝 Environment Setup (Optional)

Create `frontend/.env` (optional, for custom API):
```
VITE_API_URL=http://localhost:8000
```

Update in `frontend/src/api.js` if needed:
```javascript
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
```

---

## 💡 Tips & Tricks

1. **Fast reload**: Both servers support hot reload
2. **API Docs**: Visit http://localhost:8000/docs for interactive API testing
3. **Search trigger**: Add "latest", "what is", "how to" to trigger web search
4. **Message format**: Supports markdown in responses
5. **History**: Automatically saved after each message

---

## ⚠️ Common Issues

| Issue | Solution |
|-------|----------|
| Port 8000 in use | `lsof -i :8000` then `kill -9 <PID>` |
| Port 5173 in use | Vite auto-increments to :5174 |
| Backend not found | Check 8000 is running: `curl localhost:8000/health` |
| CORS error | Ensure backend has CORS enabled (already configured) |
| npm install fails | Delete node_modules: `rm -rf node_modules` |
| Module not found | Run: `pip install -r requirements.txt` |
| Ollama not found | Install Ollama: `ollama pull tinyllama` |

---

## 🎯 Quick Links

- **API Swagger**: http://localhost:8000/docs
- **API ReDoc**: http://localhost:8000/redoc
- **Frontend**: http://localhost:5173
- **Health Check**: http://localhost:8000/health

Enjoy! 🚀
