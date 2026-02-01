# 🔗 Server.py Integration Checklist

Follow this to add OAuth to your existing server.py

---

## 📝 Step 1: Add Imports at Top

Open `server.py` and add these imports after existing imports:

```python
# Existing imports...
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
# ... etc ...

# ===== ADD THESE IMPORTS =====
import os
from dotenv import load_dotenv
from google_auth_routes import router as google_router

# Load environment variables
load_dotenv()
# ===========================
```

---

## 📋 Step 2: Register OAuth Routes

After creating your FastAPI app and setting up CORS, add:

```python
# ==================== FASTAPI SETUP ====================

app = FastAPI(title="Search Assistant API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== ADD THIS SECTION =====
# Register Google OAuth routes
app.include_router(google_router)
# =============================

# ... rest of your existing routes ...
```

---

## ✅ Step 3: Verify It's Working

### Test 1: Check imports compile

```bash
python3 -c "from server import app"
```

Should output nothing (no errors = good!)

### Test 2: Start backend

```bash
make backend
```

Should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Test 3: Check OAuth routes registered

```bash
curl http://localhost:8000/auth/google/status
```

Should return:
```json
{
  "authenticated": false,
  "users": [],
  "count": 0
}
```

---

## 📁 Complete server.py Structure

Here's how your `server.py` should be organized:

```python
# ==================== IMPORTS ====================

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from ddgs import DDGS
import json
import os
from datetime import datetime

# NEW: Environment and OAuth imports
import os
from dotenv import load_dotenv
from google_auth_routes import router as google_router

# Load environment variables
load_dotenv()

# ==================== CONFIGURATION ====================

HISTORY_FILE = "conversation_history.json"

# Initialize LLM
llm = ChatOllama(
    model="tinyllama",
    temperature=0.2,
    num_predict=200,
    top_k=10,
    top_p=0.8
)

SEARCH_ASSISTANT_PROMPT = """..."""  # Your existing prompt

# ==================== FASTAPI SETUP ====================

app = FastAPI(title="Search Assistant API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== REGISTER ROUTERS ====================

# NEW: Google OAuth routes
app.include_router(google_router)

# ==================== EXISTING MODELS & FUNCTIONS ====================

class ChatMessage(BaseModel):
    content: str

class ChatResponse(BaseModel):
    response: str
    search_used: bool

# ... all your existing functions ...

# ==================== EXISTING ENDPOINTS ====================

@app.get("/health")
async def health_endpoint():
    return {"status": "ok", "model": "tinyllama"}

@app.post("/chat")
async def chat_endpoint(message: ChatMessage) -> ChatResponse:
    # ... your existing chat logic ...
    pass

# ==================== MAIN ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

## 🚨 Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'google_auth_routes'"

**Cause:** google_auth_routes.py file not in project root

**Solution:**
```bash
ls google_auth_routes.py  # File should exist
# If not, make sure it's in: /Users/sumankk/Desktop/MyProject/MyPersonalChatbot/
```

### Issue: "GOOGLE_CLIENT_ID not set"

**Cause:** .env file not created or not loaded

**Solution:**
```bash
# Create .env
cp .env.example .env

# Edit and add your credentials
# Verify it's loaded:
python3 -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('GOOGLE_CLIENT_ID'))"
```

### Issue: "No module named 'dotenv'"

**Cause:** python-dotenv not installed

**Solution:**
```bash
pip install python-dotenv
# or
make install-backend
```

### Issue: "No module named 'google_auth_oauthlib'"

**Cause:** Google OAuth packages not installed

**Solution:**
```bash
pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client cryptography
# or
make install-backend
```

---

## 🧪 Testing Checklist

After integration, test these:

- [ ] Backend starts without errors: `make backend`
- [ ] Health check works: `curl http://localhost:8000/health`
- [ ] OAuth status works: `curl http://localhost:8000/auth/google/status`
- [ ] OAuth login redirects: Visit `http://localhost:8000/auth/google/login`
- [ ] Can verify tokens: `curl http://localhost:8000/auth/google/verify/your-email@gmail.com`
- [ ] Existing chat works: `curl -X POST http://localhost:8000/chat -d '{"content":"hello"}'`

---

## 📊 Verify Routes Registered

After starting backend, check all routes:

```bash
curl http://localhost:8000/openapi.json | jq '.paths | keys'
```

You should see:
- `/auth/google/login`
- `/auth/google/callback`
- `/auth/google/status`
- `/auth/google/verify/{email}`
- `/auth/google/user-info/{email}`
- `/auth/google/logout`
- All your existing routes

---

## 🎯 What Should Work Now

### 1. Existing Chat Works
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"content":"Hello"}'
```

### 2. OAuth Login Works
```bash
# Visit in browser
http://localhost:8000/auth/google/login

# Should redirect to Google login
# After login, check tokens saved
ls google_tokens.json
```

### 3. User Verification Works
```bash
curl http://localhost:8000/auth/google/verify/your-email@gmail.com
```

---

## 📋 Files Modified/Created

**Modified:**
- ✏️ server.py - Added OAuth imports and routes

**Created:**
- ✨ google_oauth.py - Token manager
- ✨ google_auth_routes.py - OAuth endpoints
- ✨ .env - Your credentials
- ✨ google_tokens.json - Auto-generated after OAuth

---

## ✅ Success Criteria

Your integration is successful when:

✅ Backend starts without errors
✅ OAuth status endpoint returns `{"authenticated": false, ...}`
✅ OAuth login redirects to Google
✅ After login, `google_tokens.json` is created
✅ Tokens are encrypted (can't read raw JSON)
✅ All OAuth endpoints return 200 status
✅ Existing chat endpoint still works

---

## 🚀 Next: Implement Calendar Reader

Once OAuth is working, you can implement:

```python
# In a new file: google_calendar.py

def get_calendar_events(user_email: str, days: int = 1):
    """Get calendar events for user"""
    tokens = token_manager.get_tokens(user_email)

    # Build service with tokens
    # List events
    # Return JSON

    return events
```

Then add to server:

```python
from google_calendar import get_calendar_events

@app.get("/calendar/events/{email}")
async def calendar_events(email: str):
    events = get_calendar_events(email)
    return {"events": events}
```

---

## 💡 Pro Tips

1. **Keep console open** while testing
   - Backend logs are helpful for debugging

2. **Check .env often**
   - Most issues are from missing credentials

3. **Delete google_tokens.json** to reset
   - If testing OAuth flow again, delete to test fresh login

4. **Use Postman or curl**
   - Test endpoints before building frontend

5. **Read error messages carefully**
   - They usually tell you exactly what's wrong

---

## 📞 Support

If you get stuck:

1. Check: **GOOGLE_OAUTH_QUICK_START.md**
2. Read: **GOOGLE_OAUTH_INTEGRATION.md**
3. Reference: **GOOGLE_OAUTH_SETUP.md**
4. Look at: **google_auth_routes.py** - code is well-commented

---

## 🎊 You're Done!

Your backend now has:
- ✅ Secure OAuth authentication
- ✅ Token encryption
- ✅ User verification
- ✅ All endpoints working

**Ready for Calendar & Gmail integration!** 🚀
