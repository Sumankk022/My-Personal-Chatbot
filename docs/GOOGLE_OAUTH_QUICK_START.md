# ⚡ Google OAuth Quick Start (5 Steps)

Get Google OAuth working in 15 minutes!

---

## 🚀 Step-by-Step

### Step 1: Google Cloud Setup (5 minutes)

```bash
# 1. Go to:https://console.cloud.google.com/# 2. Create project → Enable APIs#    - Google Calendar API#    - Gmail API# 3. Create OAuth credentials#    - Type: Web application#    - Add redirect: http://localhost:8000/auth/google/callback# 4. Copy Client ID and Secret
```

**Result:** You have Client ID & Secret ✅

---

### Step 2: Generate Encryption Key (30 seconds)

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

**Result:** Copy the output (32 character key) ✅

---

### Step 3: Create .env File (1 minute)

```bash
# Copy templatecp .env.example .env# Edit .env and add:GOOGLE_CLIENT_ID=your_client_id.apps.googleusercontent.comGOOGLE_CLIENT_SECRET=your_client_secretGOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callbackENCRYPTION_KEY=your_32_char_encryption_key
```

**Result:** .env file with credentials ✅

---

### Step 4: Install Dependencies (3 minutes)

```bash
make install-backend# orpip install google-auth-oauthlib google-auth-httplib2 google-api-python-client cryptography python-dotenv
```

**Result:** All packages installed ✅

---

### Step 5: Start Backend (2 minutes)

```bash
# Update server.py to include OAuth routes# (See GOOGLE_OAUTH_INTEGRATION.md)# Start backendmake backend
```

**Result:** Backend running with OAuth ✅

---

## ✅ Verify It Works

### Test 1: Check Status

```bash
curl http://localhost:8000/auth/google/status
```

Expected: `{"authenticated": false, "users": [], "count": 0}`

### Test 2: Login

Visit in browser:

```
http://localhost:8000/auth/google/login
```

### Test 3: Verify Tokens Saved

```bash
ls -la google_tokens.json
```

File should exist! ✅

### Test 4: Check User

```bash
curl http://localhost:8000/auth/google/verify/your-email@gmail.com
```

Should show: `{"valid": true, ...}`

---

## 📋 Files Created

```
✅ google_oauth.py              - Token manager✅ google_auth_routes.py        - OAuth endpoints✅ .env.example                 - Config template✅ .env                         - Your credentials (not in git)✅ google_tokens.json           - Auto-generated (encrypted)✅ GOOGLE_OAUTH_SETUP.md        - Detailed guide✅ GOOGLE_OAUTH_INTEGRATION.md  - Integration steps✅ GOOGLE_OAUTH_QUICK_START.md  - This file
```

---

## 🔗 OAuth Flow Diagram

```
┌─────────────┐│ Your App    ││ (Frontend)  │└──────┬──────┘       │ Click "Login with Google"       ↓┌──────────────────────────────────┐│ Backend: /auth/google/login      ││ Generates authorization URL      │└──────────────────┬───────────────┘                   │ Redirect                   ↓           ┌────────────────┐           │ Google Login   │           │ (User enters   │           │  credentials)  │           └────────┬───────┘                    │ Approve Permissions                    ↓        ┌───────────────────────┐        │ Google sends code     │        │ back to your app      │        └──────────┬────────────┘                   │                   ↓    ┌───────────────────────────────┐    │ Backend: /auth/google/callback│    │ Exchanges code for tokens     │    │ Saves encrypted tokens        │    └──────────┬────────────────────┘               │ Redirect to success               ↓    ┌─────────────────────────┐    │ Frontend: /auth/success │    │ User logged in!         │    └─────────────────────────┘
```

---

## 🎯 What You Can Do Now

After OAuth is set up:

✅ **Read Calendar Events**

```python
# "What's on my schedule?"service.events().list(calendarId='primary').execute()
```

✅ **Read Emails**

```python
# "Show me unread emails"service.users().messages().list(userId='me', q='is:unread').execute()
```

✅ **Search Emails**

```python
# "Find emails from John"service.users().messages().list(userId='me', q='from:john').execute()
```

✅ **Agent Tools**

```python
# LLM can call these functionstools = [    "get_calendar_today",    "get_unread_emails",    "search_emails",    "get_email_summary"]
```

---

## 📊 API Endpoints

Endpoint

What it does

`GET /auth/google/login`

Start OAuth flow

`GET /auth/google/callback`

Handle OAuth response

`GET /auth/google/status`

Check auth status

`GET /auth/google/verify/{email}`

Verify tokens

`GET /auth/google/user-info/{email}`

Get user info

`POST /auth/google/logout`

Logout & delete tokens

---

## 🔒 Security Notes

✅ Tokens are **encrypted** before storage✅ Scopes are **read-only** (Calendar, Gmail, Profile)✅ OAuth **state** verified (prevents CSRF)✅ **Refresh tokens** stored securely✅ **No sensitive data** in logs

---

## 🆘 Quick Fixes

Error

Fix

"GOOGLE_CLIENT_ID not set"

Check `.env` exists and has values

"Invalid ENCRYPTION_KEY"

Generate new key: `python3 -c "import secrets; print(secrets.token_hex(32))"`

"Redirect URI mismatch"

Verify in Google Cloud: `http://localhost:8000/auth/google/callback`

"Tokens not saved"

Check `.env` ENCRYPTION_KEY matches

"OAuth redirect fails"

Make sure backend is running on port 8000

---

## 📚 Next: Read Full Docs

-   **GOOGLE_OAUTH_SETUP.md** - Complete Google Cloud setup
-   **GOOGLE_OAUTH_INTEGRATION.md** - Add OAuth to backend
-   **GOOGLE_OAUTH_QUICK_START.md** - This file (you are here!)

---

## ✨ You're Done!

OAuth is now fully integrated. Next steps:

1.  ✅ **Follow steps above** (15 minutes)
2.  🔜 **Create Calendar Reader** (read events)
3.  🔜 **Create Gmail Reader** (read emails)
4.  🔜 **Build Agent Tools** (LLM can use these)
5.  🔜 **Add Frontend Login** (UI button)

---

## 💡 Pro Tip

Keep your credentials safe:

```bash
# .gitignore already includes:# - .env (your credentials)# - google_tokens.json (encrypted tokens)# - oauth_state.json (temporary)
```

Never commit credentials! ✅

---

## 🎊 That's It!

You now have production-grade Google OAuth integrated into your Search Assistant.

**Everything is secure, encrypted, and ready for Calendar & Gmail integration!** 🚀

---