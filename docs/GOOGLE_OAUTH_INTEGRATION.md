# 🔗 Google OAuth Integration Guide

How to integrate Google OAuth into your existing FastAPI server.

---

## 📋 Quick Overview

You now have:
1. ✅ `google_oauth.py` - Secure token storage
2. ✅ `google_auth_routes.py` - OAuth endpoints
3. ✅ `.env.example` - Configuration template
4. ✅ Updated `requirements.txt`

---

## 🔧 Step 1: Set Up Environment

### 1.1 Create .env File

Copy `.env.example`:

```bash
cp .env.example .env
```

### 1.2 Fill in Your Credentials

Edit `.env`:

```bash
GOOGLE_CLIENT_ID=your_actual_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_actual_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
ENCRYPTION_KEY=your_generated_encryption_key
```

### 1.3 Generate Encryption Key

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output into `.env` as `ENCRYPTION_KEY`

---

## 📦 Step 2: Install Dependencies

```bash
make install-backend
# or
pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client cryptography python-dotenv
```

---

## 🔗 Step 3: Integrate into server.py

### 3.1 Add Imports at Top

```python
import os
from dotenv import load_dotenv
from google_auth_routes import router as google_router

# Load environment variables
load_dotenv()
```

### 3.2 Register OAuth Routes

After your FastAPI app is created, add:

```python
app = FastAPI(title="Search Assistant API")

# ... existing CORS setup ...

# Register Google OAuth routes
app.include_router(google_router)

# ... rest of your routes ...
```

### 3.3 Complete server.py Section

Here's the relevant part of your `server.py`:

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
import os
from dotenv import load_dotenv
from google_auth_routes import router as google_router

# Load environment variables
load_dotenv()

# ==================== FASTAPI SETUP ====================

app = FastAPI(title="Search Assistant API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== REGISTER ROUTERS ====================

# Google OAuth routes
app.include_router(google_router)

# ... rest of your existing code ...
```

---

## ✅ Step 4: Test the OAuth Flow

### 4.1 Start Backend

```bash
make backend
# or
python server.py
```

### 4.2 Check Health

```bash
curl http://localhost:8000/health
```

### 4.3 Test OAuth Status

```bash
curl http://localhost:8000/auth/google/status
```

Expected response:
```json
{
  "authenticated": false,
  "users": [],
  "count": 0
}
```

### 4.4 Initiate OAuth Flow

Visit in browser:
```
http://localhost:8000/auth/google/login
```

You'll be redirected to Google login.

### 4.5 Approve Permissions

1. Log in with your Google account
2. Review the scopes:
   - Calendar (read-only)
   - Gmail (read-only)
   - User info (email & profile)
3. Click "Allow"

### 4.6 Check if Tokens Saved

After redirect, check if file was created:

```bash
ls -la google_tokens.json
```

It should exist! ✅

### 4.7 Verify Tokens

```bash
curl http://localhost:8000/auth/google/status
```

Expected response:
```json
{
  "authenticated": true,
  "users": ["your-email@gmail.com"],
  "count": 1
}
```

---

## 🧪 Test All OAuth Endpoints

### Check Status

```bash
curl http://localhost:8000/auth/google/status
```

### Verify Tokens for Email

```bash
curl http://localhost:8000/auth/google/verify/your-email@gmail.com
```

### Get User Info

```bash
curl http://localhost:8000/auth/google/user-info/your-email@gmail.com
```

Expected output:
```json
{
  "email": "your-email@gmail.com",
  "name": "Your Name",
  "picture": "https://...",
  "verified_email": true
}
```

### Logout

```bash
curl -X POST http://localhost:8000/auth/google/logout \
  -H "Content-Type: application/json" \
  -d '{"email":"your-email@gmail.com"}'
```

---

## 📱 API Endpoints Reference

### Authentication

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/google/login` | GET | Start OAuth flow |
| `/auth/google/callback` | GET | Handle OAuth callback |
| `/auth/google/logout` | POST | Logout user |
| `/auth/google/status` | GET | Check auth status |
| `/auth/google/verify/{email}` | GET | Verify user tokens |
| `/auth/google/user-info/{email}` | GET | Get user info |

### Admin (Testing Only)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/admin/list-tokens` | GET | List all users |
| `/auth/admin/delete-all-tokens` | DELETE | Delete all tokens |

---

## 📂 Project Structure After Integration

```
MyPersonalChatbot/
├── server.py                       (updated - added OAuth routes)
├── google_oauth.py                 (new - token manager)
├── google_auth_routes.py           (new - OAuth endpoints)
├── .env                            (new - your credentials)
├── .env.example                    (template)
├── google_tokens.json              (auto-generated)
├── oauth_state.json                (auto-generated)
├── requirements.txt                (updated)
└── GOOGLE_OAUTH_SETUP.md           (documentation)
```

---

## 🔒 Security Checklist

After integration, verify:

- [ ] `.env` file created with real credentials
- [ ] `.env` is in `.gitignore`
- [ ] `google_tokens.json` is in `.gitignore`
- [ ] ENCRYPTION_KEY is strong (32+ chars)
- [ ] OAuth routes are registered in server.py
- [ ] Dependencies installed (`make install-backend`)
- [ ] Backend starts without errors
- [ ] OAuth login flow works
- [ ] Tokens are saved encrypted
- [ ] Can retrieve user info

---

## 🆘 Troubleshooting

### Error: "GOOGLE_CLIENT_ID not set"

**Problem:** Environment variables not loaded

**Solution:**
1. Check `.env` file exists in project root
2. Verify it has correct values
3. Restart backend
4. Check: `python -c "import os; print(os.getenv('GOOGLE_CLIENT_ID'))"`

### Error: "OAuth flow failed"

**Problem:** Client ID/Secret mismatch

**Solution:**
1. Go to Google Cloud Console
2. Copy exact Client ID and Secret
3. Paste into `.env`
4. Restart backend

### Error: "ENCRYPTION_KEY invalid"

**Problem:** Key format is wrong

**Solution:**
```bash
# Generate new key
python3 -c "import secrets; print(secrets.token_hex(32))"
# Paste into .env
```

### Error: "Tokens not saved"

**Problem:** Encryption key doesn't match

**Solution:**
1. Delete `google_tokens.json`
2. Verify ENCRYPTION_KEY in `.env`
3. Try OAuth flow again

### OAuth Redirect Not Working

**Problem:** Redirect URI mismatch

**Solution:**
1. Go to Google Cloud Console
2. Go to **APIs & Services** → **Credentials**
3. Edit OAuth Client ID
4. Verify redirect URI matches exactly:
   ```
   http://localhost:8000/auth/google/callback
   ```

---

## 📊 Next Steps

Once OAuth is working:

1. **Read the Docs:** Review `GOOGLE_OAUTH_SETUP.md` for details
2. **Create Calendar Reader:** Read Google Calendar events
3. **Create Gmail Reader:** Read Gmail messages
4. **Build Agent Tools:** LLM can call these
5. **Update Frontend:** Add login button
6. **Create Dashboard:** Show calendar/email data

---

## ✨ You're Set!

Your backend now has:
- ✅ Secure OAuth authentication
- ✅ Token management
- ✅ User verification
- ✅ Protected endpoints

**Next:** Build Calendar and Gmail readers!

---
