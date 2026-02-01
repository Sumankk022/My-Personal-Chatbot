# Search Assistant - Full Stack Setup

This project consists of a Python FastAPI backend and a React frontend for an ultra-fast AI search assistant.

## Project Structure

```
MyPersonalChatbot/
├── server.py                 # FastAPI backend
├── main.py                  # CLI version (original)
├── requirements.txt         # Python dependencies
├── conversation_history.json # Chat history (auto-generated)
├── frontend/                # React application
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── App.jsx
│   │   ├── api.js          # API service
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Prerequisites

- Python 3.8+
- Node.js 16+ (for frontend)
- npm or yarn

## Installation & Setup

### 1. Backend Setup

#### Install Python Dependencies

```bash
cd /Users/sumankk/Desktop/MyProject/MyPersonalChatbot

# Activate virtual environment
source .venv/bin/activate

# Install additional dependencies
pip install -r requirements.txt
```

#### Start the Backend Server

```bash
python server.py
```

The API will be available at `http://localhost:8000`

**API Endpoints:**
- `POST /chat` - Send a message and get a response
- `GET /history` - Get conversation history
- `POST /clear` - Clear all conversation history
- `GET /health` - Health check
- API Documentation: `http://localhost:8000/docs`

### 2. Frontend Setup

#### Install Dependencies

```bash
cd frontend
npm install
```

#### Start the Development Server

```bash
npm run dev
```

The React app will be available at `http://localhost:5173`

#### Build for Production

```bash
npm run build
```

## Running Both Together

### Terminal 1: Start Backend

```bash
# From project root
source .venv/bin/activate
python server.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### Terminal 2: Start Frontend

```bash
# From project root
cd frontend
npm run dev
```

You should see:
```
VITE v5.0.0  ready in 234 ms

➜  Local:   http://localhost:5173/
```

### Access the Application

Open your browser and go to: **http://localhost:5173**

## Features

✅ **Real-time Chat** - Send messages and get instant responses
✅ **Web Search Integration** - Automatic web search for relevant queries
✅ **Conversation History** - Persisted chat history
✅ **Search Indicator** - Badge shows when web search was used
✅ **Responsive Design** - Works on desktop and mobile
✅ **Clear History** - Clear all conversations with one click

## Usage Examples

Try these queries:
- "What is machine learning?"
- "How to install Node.js?"
- "Latest AI developments 2026"
- "React vs Vue comparison"
- "How to fix npm install errors"

## API Documentation

After starting the backend, view interactive API docs:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Troubleshooting

### Backend Issues

**Port 8000 already in use:**
```bash
# Change port in server.py
uvicorn.run(app, host="0.0.0.0", port=8001)
```

**Module not found errors:**
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

**Model not found (tinyllama):**
- Make sure Ollama is installed and running
- Run: `ollama pull tinyllama`

### Frontend Issues

**Cannot connect to backend:**
- Check backend is running on port 8000
- Check browser console for CORS errors
- Update API_BASE_URL in `frontend/src/api.js` if needed

**npm install fails:**
```bash
rm -rf node_modules package-lock.json
npm install
```

**Port 5173 already in use:**
- The dev server will automatically use the next available port
- Check terminal output for the actual URL

## Technology Stack

**Backend:**
- FastAPI (Python web framework)
- LangChain (LLM orchestration)
- Ollama (Local LLM runtime)
- DuckDuckGo (Web search)

**Frontend:**
- React 18 (UI library)
- Vite (Build tool)
- Axios (HTTP client)
- CSS3 (Styling)

## File Reference

**Backend Files:**
- `server.py` - FastAPI application with endpoints
- `main.py` - Original CLI version
- `requirements.txt` - Python packages

**Frontend Files:**
- `frontend/src/App.jsx` - Main component
- `frontend/src/components/` - Chat UI components
- `frontend/src/api.js` - Backend communication
- `frontend/vite.config.js` - Vite configuration

## Performance Tips

1. **Backend**: Temperature is set to 0.2 for factual consistency
2. **Frontend**: Uses lazy loading for chat messages
3. **Search**: Limits results based on query intent (3-5 results)
4. **Caching**: Browser caches conversation history

## Next Steps

- Customize styling in component CSS files
- Add user authentication
- Deploy to cloud (AWS, Heroku, Vercel, etc.)
- Add more search providers
- Implement real-time WebSocket updates
