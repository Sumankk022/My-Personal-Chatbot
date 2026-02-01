# 🔐 Google OAuth 2.0 Setup - Complete Guide

This guide walks you through setting up Google OAuth for Calendar & Gmail integration.

---

## 📋 What You'll Get

After completing this setup, your bot will be able to:
- ✅ Authenticate users with Google
- ✅ Read Google Calendar events
- ✅ Read Gmail messages
- ✅ Securely store tokens
- ✅ Refresh tokens automatically

---

## 🔑 Step 1: Create Google Cloud Project

### 1.1 Go to Google Cloud Console
```
https://console.cloud.google.com/
```

### 1.2 Create a New Project

1. Click the **Project Dropdown** (top left)
2. Click **"NEW PROJECT"**
3. Enter name: `SearchAssistant` or your preferred name
4. Click **CREATE**
5. Wait for project to be created (1-2 minutes)

### 1.3 Select Your Project
- Once created, select it from the dropdown

---

## 📡 Step 2: Enable Required APIs

### 2.1 Enable Google Calendar API

1. Go to: **APIs & Services** → **Library**
2. Search for: `Google Calendar API`
3. Click the result
4. Click **ENABLE**
5. Wait for it to enable

### 2.2 Enable Gmail API

1. Go back to: **APIs & Services** → **Library**
2. Search for: `Gmail API`
3. Click the result
4. Click **ENABLE**
5. Wait for it to enable

### ✅ Verify Both APIs are Enabled

Go to **APIs & Services** → **Enabled APIs & Services**

You should see:
- ✓ Google Calendar API
- ✓ Gmail API

---

## 🔐 Step 3: Create OAuth 2.0 Credentials

### 3.1 Create OAuth Consent Screen

1. Go to: **APIs & Services** → **OAuth consent screen**
2. Choose **User Type**: `External`
3. Click **CREATE**

### 3.2 Fill in Consent Screen (Part 1)

**App Information:**
- App name: `Search Assistant`
- User support email: `your-email@gmail.com`
- Developer contact: `your-email@gmail.com`

Click **SAVE AND CONTINUE**

### 3.3 Add Scopes (Part 2) - IMPORTANT!

**Add or remove scopes:**

Click **ADD OR REMOVE SCOPES**

Search for and add these scopes:

```
https://www.googleapis.com/auth/calendar.readonly
https://www.googleapis.com/auth/gmail.readonly
https://www.googleapis.com/auth/userinfo.email
https://www.googleapis.com/auth/userinfo.profile
```

Steps:
1. In the search box, paste each scope
2. Click the checkbox to select it
3. Repeat for each scope
4. Click **UPDATE**

5. **IMPORTANT**: Verify all 4 scopes are selected
6. Click **SAVE AND CONTINUE**

### 3.4 Test Users (Part 3)

Add your test accounts:

1. Click **ADD USERS**
2. Enter: `your-email@gmail.com`
3. Click **ADD**
4. Click **SAVE AND CONTINUE**

### 3.5 Summary (Part 4)

Review everything, then click **BACK TO DASHBOARD**

---

## 🔑 Step 4: Create OAuth Client ID

### 4.1 Create Credentials

1. Go to: **APIs & Services** → **Credentials**
2. Click **+ CREATE CREDENTIALS**
3. Select: **OAuth client ID**

### 4.2 Configure OAuth Client

**Application type:**
- Select: `Web application`

**Name:**
- Enter: `SearchAssistant-OAuth`

**Authorized JavaScript origins:**
```
http://localhost:5173
http://localhost:3000
http://localhost:8000
```

Click **ADD URI** for each (or paste all)

**Authorized redirect URIs:**
```
http://localhost:8000/api/auth/callback
http://localhost:8000/auth/callback
```

Click **ADD URI** for each

### 4.3 Create Client

Click **CREATE**

You'll see a popup with:
- **Client ID** (long string)
- **Client Secret** (keep secret!)

---

## 💾 Step 5: Save Your Credentials

### 5.1 Download Credentials File

1. In the popup, click **DOWNLOAD JSON** (or skip if you'll copy manually)
2. This downloads: `client_secret_XXXXX.json`

### 5.2 Copy Your Credentials

From the popup, copy:

**Client ID:**
```
YOUR_CLIENT_ID_HERE
```

**Client Secret:**
```
YOUR_CLIENT_SECRET_HERE
```

Keep these safe! You'll need them in the next step.

---

## 🛠️ Step 6: Backend Configuration

### 6.1 Create Environment File

Create `.env` file in your project root:

```bash
# Google OAuth
GOOGLE_CLIENT_ID=YOUR_CLIENT_ID_HERE
GOOGLE_CLIENT_SECRET=YOUR_CLIENT_SECRET_HERE
GOOGLE_REDIRECT_URI=http://localhost:8000/api/auth/callback

# Encryption (generate with: python -c "import secrets; print(secrets.token_hex(32))")
ENCRYPTION_KEY=generate_a_random_string_here
```

### 6.2 Generate Encryption Key

Run this to generate a secure encryption key:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output and paste it into `.env` as `ENCRYPTION_KEY`

### 6.3 Update requirements.txt

Add these packages:

```bash
google-auth-oauthlib
google-auth-httplib2
google-api-python-client
cryptography
python-dotenv
```

Install them:

```bash
make install-backend
# or
pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client cryptography python-dotenv
```

---

## 📝 Step 7: Create Token Storage

### 7.1 Create Token Manager

Create file: `google_oauth.py`

```python
import os
import json
from cryptography.fernet import Fernet
from pathlib import Path
from datetime import datetime

class TokenManager:
    """Securely store and manage Google OAuth tokens"""

    def __init__(self):
        self.tokens_file = Path("google_tokens.json")
        self.encryption_key = os.getenv("ENCRYPTION_KEY")

        if not self.encryption_key:
            raise ValueError("ENCRYPTION_KEY not set in .env")

        self.cipher = Fernet(self.encryption_key.encode())

    def save_tokens(self, user_email: str, tokens: dict):
        """Save tokens (encrypted)"""
        try:
            # Load existing tokens
            all_tokens = self._load_all_tokens()

            # Encrypt and save
            token_json = json.dumps(tokens)
            encrypted = self.cipher.encrypt(token_json.encode()).decode()

            all_tokens[user_email] = {
                "encrypted_token": encrypted,
                "created_at": datetime.now().isoformat()
            }

            with open(self.tokens_file, "w") as f:
                json.dump(all_tokens, f)

            print(f"✅ Tokens saved for {user_email}")

        except Exception as e:
            print(f"❌ Error saving tokens: {e}")
            raise

    def get_tokens(self, user_email: str) -> dict:
        """Retrieve tokens (decrypted)"""
        try:
            all_tokens = self._load_all_tokens()

            if user_email not in all_tokens:
                return None

            encrypted_token = all_tokens[user_email]["encrypted_token"]
            token_json = self.cipher.decrypt(encrypted_token.encode()).decode()

            return json.loads(token_json)

        except Exception as e:
            print(f"❌ Error loading tokens: {e}")
            return None

    def delete_tokens(self, user_email: str):
        """Delete stored tokens"""
        try:
            all_tokens = self._load_all_tokens()

            if user_email in all_tokens:
                del all_tokens[user_email]

                with open(self.tokens_file, "w") as f:
                    json.dump(all_tokens, f)

                print(f"✅ Tokens deleted for {user_email}")

        except Exception as e:
            print(f"❌ Error deleting tokens: {e}")
            raise

    def _load_all_tokens(self) -> dict:
        """Load all stored tokens"""
        if not self.tokens_file.exists():
            return {}

        with open(self.tokens_file, "r") as f:
            return json.load(f)
```

---

## 🔗 Step 8: OAuth Flow Endpoints

### 8.1 Create OAuth Routes

Create file: `google_auth_routes.py`

```python
from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
import os
from google_oauth import TokenManager

router = APIRouter(prefix="/auth", tags=["auth"])
token_manager = TokenManager()

SCOPES = [
    'https://www.googleapis.com/auth/calendar.readonly',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile',
]

@router.get("/google/login")
async def google_login():
    """Redirect user to Google login"""

    flow = Flow.from_client_config(
        {
            "installed": {
                "client_id": os.getenv("GOOGLE_CLIENT_ID"),
                "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=SCOPES
    )

    flow.redirect_uri = os.getenv("GOOGLE_REDIRECT_URI")

    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true'
    )

    # Store state in session or DB (simplified here)
    with open("oauth_state.txt", "w") as f:
        f.write(state)

    return RedirectResponse(url=authorization_url)

@router.get("/auth/callback")
async def google_callback(code: str = None, state: str = None):
    """Handle Google OAuth callback"""

    if not code:
        raise HTTPException(status_code=400, detail="No authorization code")

    try:
        flow = Flow.from_client_config(
            {
                "installed": {
                    "client_id": os.getenv("GOOGLE_CLIENT_ID"),
                    "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=SCOPES
        )

        flow.redirect_uri = os.getenv("GOOGLE_REDIRECT_URI")

        # Exchange code for tokens
        flow.fetch_token(code=code)
        credentials = flow.credentials

        # Get user info
        service = build('people', 'v1', credentials=credentials)
        user_info = service.people().get(
            resourceName='people/me',
            personFields='emailAddresses'
        ).execute()

        user_email = user_info['emailAddresses'][0]['value']

        # Save tokens
        tokens = {
            'access_token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': credentials.scopes,
        }

        token_manager.save_tokens(user_email, tokens)

        # Redirect to frontend with success
        return RedirectResponse(
            url=f"http://localhost:5173/auth/success?email={user_email}"
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/google/logout")
async def google_logout(email: str):
    """Logout and delete tokens"""
    token_manager.delete_tokens(email)
    return {"status": "logged out"}

@router.get("/google/status")
async def google_status():
    """Check OAuth status"""
    tokens_file = Path("google_tokens.json")
    if tokens_file.exists():
        with open(tokens_file) as f:
            tokens = json.load(f)
        return {"authenticated": True, "users": list(tokens.keys())}
    return {"authenticated": False, "users": []}
```

---

## 🧪 Step 9: Testing OAuth Flow

### 9.1 Add Routes to server.py

In your `server.py`, add:

```python
from google_auth_routes import router as google_router

app.include_router(google_router)
```

### 9.2 Test the Login Flow

1. Start your backend:
```bash
make backend
```

2. Visit in browser:
```
http://localhost:8000/auth/google/login
```

3. You'll be redirected to Google login
4. Log in with your account
5. Approve the permissions
6. Should redirect back to your app

### 9.3 Verify Tokens Saved

Check if `google_tokens.json` was created:

```bash
ls -la google_tokens.json
```

If it exists, OAuth is working! ✅

---

## 📊 Step 10: .gitignore Configuration

Add to `.gitignore`:

```bash
# Google OAuth
google_tokens.json
oauth_state.txt
.env
client_secret*.json
```

---

## 🔒 Security Checklist

- [ ] ENCRYPTION_KEY in `.env` (not in code)
- [ ] Client secret in `.env` (not in code)
- [ ] `.env` in `.gitignore`
- [ ] Tokens encrypted before storage
- [ ] HTTPS in production
- [ ] Refresh token stored securely
- [ ] Scopes are read-only (for now)

---

## 🚀 Next Steps

Once OAuth is working:

1. **Create Calendar Reader** (read events)
2. **Create Gmail Reader** (read emails)
3. **Create Agent Tools** (LLM can call these)
4. **Frontend Login Button** (UI for OAuth)
5. **Dashboard** (show calendar/emails)

---

## 🆘 Troubleshooting

### "Invalid client ID"
- Check `.env` file has correct CLIENT_ID
- Verify it matches Google Cloud Console

### "Redirect URI mismatch"
- Make sure redirect URI in code matches Google Console exactly
- Default: `http://localhost:8000/auth/callback`

### "ENCRYPTION_KEY not set"
- Generate: `python -c "import secrets; print(secrets.token_hex(32))"`
- Add to `.env`

### "No scopes error"
- Verify all 4 scopes added in consent screen
- Restart backend after changing `.env`

### "Authorization failed"
- Make sure you added your email as test user
- Try logout and login again
- Check browser console for errors

---

## 📚 Files Created

```
MyPersonalChatbot/
├── .env                          (create this - not in git)
├── google_oauth.py               (token storage)
├── google_auth_routes.py         (OAuth endpoints)
├── google_tokens.json            (auto-generated)
└── GOOGLE_OAUTH_SETUP.md         (this file)
```

---

## ✅ You're Ready!

Once OAuth login works, you have:
- ✅ Secure token storage
- ✅ User authentication
- ✅ Auto-refresh capability
- ✅ Encrypted credentials

**Next:** Build Calendar & Gmail readers!

---
