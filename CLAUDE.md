# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Personal Chatbot** - A full-stack AI chatbot application that combines a local LLM (via Ollama), web search capabilities, and Google Workspace integration (Gmail, Calendar). The assistant can answer questions, search the web, and access user's email and calendar data with OAuth authentication.

## Tech Stack

- **Backend**: FastAPI (Python)
  - LLM: Hugging Face Inference API (Cloud-based, no local resources)
  - Web Search: DuckDuckGo (DDGS)
  - Google APIs: Gmail, Calendar, OAuth 2.0
  - LangChain Core: For message management
  - Default Model: Zephyr 7B (fast, good quality)

- **Frontend**: React 18 + Vite
  - Axios for API calls
  - ESLint for code quality

## Project Structure

```
MyPersonalChatbot/
├── server.py                 # FastAPI application entry point
├── main.py                   # LLM and conversation logic
├── google_auth_routes.py     # Google OAuth endpoints
├── gmail_routes.py           # Gmail API routes
├── calendar_routes.py        # Calendar API routes
├── google_oauth.py           # OAuth token management & encryption
├── google_services.py        # Google API service builders
├── requirements.txt          # Python dependencies
├── Makefile                  # Development commands
├── .env.example              # Environment variables template
├── frontend/                 # React Vite application
│   ├── src/
│   │   ├── App.jsx          # Main app component (OAuth, chat, history)
│   │   ├── api.js           # API client for backend communication
│   │   ├── main.jsx         # React entry point
│   │   └── components/      # Reusable components
│   │       ├── ChatWindow   # Message display area
│   │       ├── InputArea    # User input field
│   │       ├── Header       # App header with auth buttons
│   │       └── Message      # Individual message component
│   └── package.json         # Node dependencies
└── docs/                    # Documentation
```

## Hugging Face Setup Instructions

### Quick Start (Free Tier)

```bash
# 1. Install dependencies
make install-backend

# 2. Create .env (no API token needed for free tier)
cp .env.example .env
# Leave HF_API_TOKEN blank

# 3. Start backend (uses free Hugging Face)
make backend

# 4. In another terminal, start frontend
make frontend

# 5. Open http://localhost:5173
```

### With Paid Hugging Face Token (Recommended)

```bash
# 1. Get token from https://huggingface.co/settings/tokens

# 2. Update .env
echo "HF_API_TOKEN=hf_YOUR_TOKEN_HERE" >> .env

# 3. Install and run
make install
make backend
make frontend
```

## Common Development Commands

### Setup & Installation
```bash
make install              # Install both backend and frontend dependencies
make install-backend      # Python venv + pip install
make install-frontend     # npm install for frontend
make setup                # Alias for install (complete setup)
```

### Running the Application
```bash
make run                   # Start both backend and frontend (requires 2 terminals)
make backend              # Run FastAPI server only (port 8000)
make frontend             # Run Vite dev server only (port 5173)
```

### Development & Testing
```bash
make lint                 # Run ESLint on frontend code
make format               # Format frontend code with Prettier
make health               # Check if both servers are running
make api-docs            # Open Swagger UI at localhost:8000/docs
make api-test            # Test /chat endpoint with sample request
make stop                 # Kill running backend and frontend processes
```

### Cleanup
```bash
make clean               # Remove Python caches and Vite build files
make clean-all           # Full cleanup: removes .venv and node_modules
make reset               # Alias for clean-all
```

## Architecture & Data Flow

### Backend Architecture

**Entry Point**: `server.py` initializes FastAPI with CORS, registers routers, and starts Uvicorn on port 8000.

**Request Processing Flow**:
1. Frontend sends message to `/chat` endpoint
2. **Load Conversation Context**: `load_chat_history_to_session()` loads up to 10 previous messages from persistent storage
3. **Understand Context**: LLM receives full conversation history to understand prior discussions and maintain coherence
4. `enhance_with_google_context()` checks if user is asking about Gmail/Calendar
5. If Google data is needed and user is authenticated:
   - Fetch Gmail/Calendar data using Google APIs
   - Append data to user's query as context
6. Query + all previous messages + context passed to LLM via LangChain
7. LLM processes with `tinyllama` model (optimized for speed)
8. Response returned with `search_used` flag
9. Both messages saved to persistent `conversation_history.json` for future context

**Key Components**:
- `main.py`: Conversation history, LLM initialization, message formatting
- `server.py`: FastAPI app, /chat endpoint, Google context enhancement
- `google_oauth.py`: Secure token management with Fernet encryption
- `google_services.py`: Builders for Gmail and Calendar services
- `google_auth_routes.py`: OAuth login, callback, status check
- `gmail_routes.py`: Email fetching and summarization
- `calendar_routes.py`: Calendar event retrieval

**LLM Configuration** (`tinyllama` model):
- `temperature=0.2`: Low temp for consistent, instruction-following responses
- `num_predict=200`: Limit response length for speed
- `top_k=10, top_p=0.8`: Token sampling parameters

### Frontend Architecture

**Component Hierarchy**:
```
App (main state management)
├── Header (auth buttons, clear history)
├── ChatWindow (message display + scroll management)
│   └── Message (individual message render)
└── InputArea (user input form)
```

**State Management** (all in App.jsx):
- `messages`: Chat history array
- `loading`: API request state
- `userEmail`, `isAuthenticated`: OAuth state
- `error`: Error message display

**API Client** (`api.js`):
- `chatAPI.sendMessage()`: POST to /chat
- `chatAPI.getHistory()`: GET conversation history
- `chatAPI.clearHistory()`: DELETE conversation
- `googleAPI.initiateLogin()`: Redirect to OAuth
- `googleAPI.checkStatus()`: Check logged-in users
- `googleAPI.logout()`: Clear user authentication

### Data Persistence & Conversation Context

**Conversation History**: Stored in `conversation_history.json` (local file)
- All messages persisted to disk after each `/chat` request
- Loaded on each new chat session via `load_chat_history_to_session()`
- **Context Window**: Most recent `MAX_CONTEXT_MESSAGES` (default 10) messages loaded into memory
  - Keeps up to 10 previous user/assistant messages for LLM context
  - Prevents context from overwhelming the model and slowing down responses
  - Full history maintained in JSON for user to view via `/history` endpoint
- Can be cleared via `/clear` endpoint (clears both persistent and in-memory history)

**How Context is Used by LLM**:
- System prompt emphasizes understanding conversation context
- LLM receives `[SystemMessage, PreviousUserMsg, PreviousAssistantMsg, ..., CurrentUserMsg]`
- LLM can reference earlier questions/answers and provide coherent multi-turn responses
- Even if server restarts, loading the last 10 messages maintains conversation continuity

**Google Tokens**: Stored in encrypted `google_tokens.json`
- Encrypted with Fernet (symmetric encryption)
- Encryption key from `ENCRYPTION_KEY` env variable
- Per-user token storage by email

## Environment Configuration

### Using Hugging Face (Default)

Create `.env` file (never commit to git):
```
# Hugging Face (OPTIONAL - leave empty for free tier)
HF_API_TOKEN=hf_YOUR_TOKEN_HERE

# Google OAuth Configuration
GOOGLE_CLIENT_ID=your_client_id_here
GOOGLE_CLIENT_SECRET=your_client_secret_here
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback

# Encryption Key for Token Storage
ENCRYPTION_KEY=your_encryption_key_here
# Generate with: python -c "import secrets; print(secrets.token_hex(32))"

BACKEND_PORT=8000
FRONTEND_URL=http://localhost:5173
```

See `.env.example` for template.

### Hugging Face Setup

**Free Tier** (No API key needed, but slower and rate-limited):
```bash
# Just leave HF_API_TOKEN blank in .env
# Works out of the box!
```

**Paid Tier** (Faster, recommended for production):
1. Go to https://huggingface.co/join
2. Create account and verify email
3. Settings → Access Tokens → New token
4. Select "read" permission
5. Copy the token (starts with `hf_`)
6. Add to `.env`:
   ```
   HF_API_TOKEN=hf_YOUR_TOKEN_HERE
   ```

### Available Models

In `server.py` line 57, you can change the model:

```python
HF_MODEL = "HuggingFaceH4/zephyr-7b-beta"  # Current (fast, good quality)
# HF_MODEL = "mistralai/Mistral-7B-Instruct-v0.1"  # Alternative (very fast)
# HF_MODEL = "NousResearch/Nous-Hermes-2-Mistral-7B-DPO"  # Alternative (good for instructions)
```

**Model Comparison**:
- Zephyr 7B: Fastest, best instruction-following, **recommended**
- Mistral 7B: Balanced speed and quality
- Nous-Hermes: Excellent for complex tasks but slightly slower

## Google OAuth Flow

1. **Frontend**: User clicks "Login with Google" → calls `/auth/google` redirect
2. **Backend**: Generates random state (CSRF protection) → redirects to Google OAuth URL
3. **Google**: User grants permissions
4. **Backend**: Receives authorization code → exchanges for tokens → stores encrypted tokens
5. **Backend**: Redirects to frontend with email query param
6. **Frontend**: Displays authenticated user, enables Gmail/Calendar features

**Token Refresh**: Automatic when access token expires (happens transparently)

## Working with Google APIs

### Accessing Gmail
```python
from google_services import build_gmail_service
service = build_gmail_service(user_email, token_manager)
# Use service.users().messages().list() or get()
```

### Accessing Calendar
```python
from google_services import build_calendar_service
service = build_calendar_service(user_email, token_manager)
# Use service.events().list() or get()
```

### Token Management
```python
from google_oauth import get_token_manager
token_manager = get_token_manager()
tokens = token_manager.get_tokens(user_email)  # Get stored tokens
token_manager.save_tokens(user_email, tokens)  # Save/update tokens
```

## Google Calendar Integration

### Calendar Query Support

The model can answer questions about your Google Calendar for various time periods:

**Supported Date References** (detected by `detect_calendar_date_range()`):
- "today" - Today's schedule
- "tomorrow" - Tomorrow's schedule
- "this week" - This week's events
- "next week" - Next week's events
- "weekend" - Upcoming weekend events
- Any calendar-related query without explicit date defaults to today

**How It Works**:
1. Model detects calendar intent from keywords: `calendar`, `schedule`, `meeting`, `event`, `appointment`, `do i have`, etc.
2. Automatically fetches events for the detected date range
3. Extracts event titles and times
4. Provides clear response like: "You have 3 meetings tomorrow: Team standup at 09:00, Project review at 14:00, and Client call at 16:30"

**Example Queries**:
```
"Do I have anything in my google calendar for tomorrow?"
→ Response: "Tomorrow you have 2 events: Planning meeting at 10:00 AM and Lunch with Sarah at 12:30 PM"

"What's my schedule for this week?"
→ Response: Shows all events across the week organized by day

"Am I free this weekend?"
→ Response: "No events scheduled for the weekend"

"Do I have any meetings today?"
→ Response: Lists today's meetings with times
```

### Calendar Data Format

The calendar data is presented to the model with **explicit real-time markers**:
```
[REAL-TIME CALENDAR DATA - FETCHED NOW]
🔴 CALENDAR DATA FOR TOMORROW'S SCHEDULE:
======================================================================
✓ NO EVENTS FOUND
This means you have NO meetings, appointments, or events scheduled.
======================================================================
[END CALENDAR DATA]
```

The model is **explicitly instructed**:
- ONLY use events in the marked calendar section
- If it says "NO EVENTS FOUND" → there are truly no events (not uncertainty)
- Ignore any mentions of meetings from conversation history
- Use ONLY real-time calendar data, not conversation context

### Debugging Calendar Hallucination Issues

**Problem**: Model says you have events when you actually don't (with placeholder text like `[Team Name]`, `[Time]`, specific dates, times, locations, attendees)

**Root Cause**: Either:
1. Calendar data is not being sent to the model (authentication/API failure)
2. Model is ignoring the calendar data and hallucinating instead

**QUICK DIAGNOSIS** (Run this first):

```bash
# Replace with your actual Gmail address
./debug_calendar.sh your-email@gmail.com
```

This script will:
- ✓ Check if Google Calendar API is accessible
- ✓ Show EXACTLY what data the model is receiving
- ✓ Tell you if calendar data is included or missing
- ✓ Provide specific solution based on findings

**Example output if calendar data IS being sent:**
```
✓ Calendar data IS being included in the message to the model
The enhanced input contains:
[REAL-TIME CALENDAR DATA - FETCHED NOW]
🔴 CALENDAR DATA FOR TOMORROW'S SCHEDULE:
============================================================
✓ NO EVENTS FOUND
This means you have NO meetings, appointments, or events scheduled.
```

**Example output if calendar data is NOT being sent:**
```
❌ Calendar data is NOT being included!
This means the model has no real data and is hallucinating.
```

**STEP-BY-STEP DEBUGGING**:

#### Step 1: Check Authentication Status
```bash
# From frontend, look for:
# - Green "Login with Google" button changed to show your email
# - If you see "Login with Google" button, you're NOT authenticated

# Verify in URL: After login, you should see email parameter
# http://localhost:5173/?email=your-email@gmail.com
```

#### Step 2: Verify Calendar API Access
```bash
# Replace YOUR_EMAIL with your actual Google email
curl http://localhost:8000/debug/calendar/YOUR_EMAIL@gmail.com
```

**Expected response if authenticated:**
```json
{
  "status": "success",
  "events_found": 0,
  "events": []
}
```

**If you get this:**
```json
{
  "status": "error",
  "error": "User not authenticated"
}
```
→ You're not properly logged in. Try logging in again.

#### Step 3: Check Server Logs While Querying
Run backend and watch logs:
```bash
make backend
# In another terminal, ask: "Do I have anything in my google calendar for tomorrow?"
# Watch the backend terminal for messages like:
# ✓ Google data added (Calendar/Gmail): 1250 chars
# ✓ Calendar data confirmed in enhanced input
# Calendar API called for Tomorrow's - Found 0 events
```

**What each message means**:
- ✓ Google data added = Calendar/emails were fetched
- ✓ Calendar data confirmed = Real data was added (not hallucination)
- Calendar API called = Confirms API was invoked
- Found 0 events = No events in that period

**If you see**:
- ⚠ No Google data added = Authentication failed
- No "Calendar data confirmed" = API failed silently

#### Step 4: Clear All History and Re-test
```bash
# Clear conversation history (removes old context)
curl -X POST http://localhost:8000/clear

# Re-authenticate by logging in again in the frontend
# Ask the question again
```

#### Step 5: If Still Hallucinating
**Reduce conversation context** in `server.py`:
```python
# Current:
MAX_CONTEXT_MESSAGES = 5

# Try reducing to:
MAX_CONTEXT_MESSAGES = 3
```

This reduces the model's access to old conversation history where meetings might have been mentioned.

**Restart backend after changing**:
```bash
make backend
```

---

## If Debug Shows Calendar Data IS Being Sent But Model Still Hallucinating

This means the **TinyLLM model cannot follow the complex instructions properly**.

**Solution**: You need a more capable model. Options:

### Option 1: Use Ollama with a Better Model
```bash
# Stop current server
make stop

# Pull a better model (requires ~5-10GB space)
ollama pull mistral    # Better at following instructions than tinyllama
# or
ollama pull neural-chat # Good balance of size and capability

# Update server.py: Change line 49
# FROM:
llm = ChatOllama(model="tinyllama", ...)

# TO:
llm = ChatOllama(model="mistral", ...)
# or
llm = ChatOllama(model="neural-chat", ...)

# Restart
make backend
```

### Option 2: Use OpenAI/Claude API (Requires API Key)
Better reliability but requires paid API. See `server.py` for integration examples.

### Why TinyLLM Hallucination Happens

TinyLLM is extremely small (~1B parameters) and:
- Struggles with complex instructions
- Often reverts to training patterns (making up calendar formats)
- Cannot reliably ignore conversation history
- Not designed for instruction-following

**Recommended**: Use `mistral` model from Ollama for better results.

## Email Summarization Feature

### Email Summary Requests

When you ask the assistant to read and summarize your emails, it recognizes specific patterns:

**Supported Patterns** (detected by `detect_email_summary_request()`):
- "read my last 10 mails"
- "summarize 10 emails"
- "show 10 emails"
- "fetch my last 5 emails"
- Any variation: `{read/summarize/show/fetch} {my} {last} {NUMBER} {mail/email}`

**What Happens**:
1. Model detects the number of emails requested (capped at 20 max)
2. Fetches that many emails from Gmail inbox
3. Extracts: Subject, Sender, and email preview (first 200 chars)
4. Formats them with special "EMAILS TO SUMMARIZE" marker
5. Model reads the instruction and provides 1-2 sentence summary

**Example**:
```
User: "Read my last 10 mails and summarize them"

Model Response: "You have 4 work-related emails about the Q1 project status,
2 notifications about upcoming team meetings, 2 promotional emails from vendors,
and 2 personal messages from family."
```

### Email Body Extraction

The `extract_email_body()` function:
- Handles multipart email formats
- Decodes base64-encoded email content
- Limits preview to 200 characters for conciseness
- Gracefully handles emails with no readable body

## Web Search Integration

**Search Intent Detection** (`detect_search_intent()`):
- Analyzes query keywords to determine intent type
- Intent types: fact_lookup, how_to, comparison, latest_updates, troubleshooting
- Optimizes number of results based on intent

**Search Execution** (`web_search()`):
- Uses DuckDuckGo DDGS API (no API key needed)
- Returns up to 4 results formatted with title + truncated body (120 chars)
- Fails silently if no results (returns empty string)

## Configuring Conversation Context

### Context Window Size

The LLM receives previous messages to understand conversation context. This is controlled by `MAX_CONTEXT_MESSAGES` in `server.py`:

```python
MAX_CONTEXT_MESSAGES = 10  # Keep last 10 user/assistant messages as context
```

**Trade-offs**:
- **Higher values** (e.g., 20): More conversation context, but slower responses and more tokens used
- **Lower values** (e.g., 5): Faster responses, but loses context of older discussions
- **Default (10)**: Balanced for TinyLLM's speed and reasonable context awareness

To adjust, edit `server.py`:
```python
# More context = slower but more aware
MAX_CONTEXT_MESSAGES = 20

# Less context = faster but less aware
MAX_CONTEXT_MESSAGES = 5
```

### Verifying Context is Being Used

Check server logs when running `make backend` - you'll see:
```
Context: Using 8 previous messages for context understanding
```

This confirms the LLM is receiving previous messages when processing the new query.

## Important Implementation Details - Preventing Hallucination

### Real-Time Data vs Conversation History

The model has access to:
1. **Real-time data** (fetched NOW): Calendar events, emails, search results
2. **Conversation history** (previous messages): Earlier questions and answers

**The Risk**: The model can confuse old calendar information from conversation history with current real-time data.

**How We Prevent This**:
- Calendar data is wrapped in `[REAL-TIME CALENDAR DATA - FETCHED NOW]` markers
- System prompt explicitly says: "If conversation history conflicts with real-time data, use the real-time data"
- Model is instructed: "Do NOT make up, invent, or assume events exist"
- When no events are found, we explicitly state "NO EVENTS FOUND" (not silence)

**If You Still Get Wrong Data**:
1. Verify actual calendar data: `curl http://localhost:8000/debug/calendar/YOUR_EMAIL@gmail.com`
2. Clear conversation history: `curl -X POST http://localhost:8000/clear`
3. Ask the question again (now with no confusing context history)

### Context Window Size and Hallucinations

The `MAX_CONTEXT_MESSAGES = 10` setting controls how many previous messages are loaded:
- **Larger value** = More context, but higher risk of mixing old info with new queries
- **Smaller value** = Less confusion, but loses conversation continuity

If hallucinations worsen with larger MAX_CONTEXT_MESSAGES, reduce it:
```python
MAX_CONTEXT_MESSAGES = 5  # More conservative, less hallucination risk
```

## Common Development Tasks

### Adding a New API Endpoint

1. Create endpoint in `server.py` or new route file
2. Define request/response Pydantic models
3. Register router in `server.py` if in separate file: `app.include_router(router)`
4. Add corresponding API function in `frontend/src/api.js`
5. Call from React component using `chatAPI.methodName()`

### Integrating New Google API

1. Add API scope to `google_auth_routes.py` `SCOPES` list
2. Create service builder function in `google_services.py`
3. Create route handler in new file (e.g., `google_contacts_routes.py`)
4. Register router in `server.py`
5. Add intent detection in `enhance_with_google_context()` if auto-fetching needed

### Modifying LLM Behavior

Edit settings in `main.py`:
- `temperature`: 0.0-1.0 (lower = more deterministic)
- `num_predict`: Max tokens per response
- `SEARCH_ASSISTANT_PROMPT`: System prompt for LLM instructions
- Model name: Change `model="tinyllama"` to use different Ollama model

### Testing API Endpoints

Use provided commands:
```bash
make api-test                    # Test /chat with sample message
curl -X GET http://localhost:8000/docs  # Interactive Swagger UI
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{"content":"test"}'
```

### Testing Email Summarization

After logging in with Google OAuth:

```bash
# Test from frontend: Just type these in the chat
"read my last 10 mails"
"summarize 5 emails"
"show my last 10 emails and summarize"

# Or via curl (requires user_email parameter)
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "content": "read my last 10 mails",
    "user_email": "your-email@gmail.com"
  }' | jq .response
```

## Important Implementation Details

### Message History Format
```json
{
  "messages": [
    {
      "role": "user",
      "content": "message text",
      "timestamp": "2025-01-31T12:00:00"
    },
    {
      "role": "assistant",
      "content": "response text",
      "timestamp": "2025-01-31T12:00:01"
    }
  ]
}
```

### OAuth State Management
- State token stored in `oauth_state.json` (temporary, should be session-based in production)
- Prevents CSRF attacks by validating state parameter in callback
- Generated per login attempt

### Search Optimization
- Fact lookup queries remove prefix ("what is Python" → searches "Python")
- Latest updates queries get 5 results instead of default
- Bodies truncated to 120 chars for speed
- Empty results return empty string (fail-silent for graceful degradation)

### CORS Configuration
```python
allow_origins=["http://localhost:5173", "http://localhost:3000", "*"]
```
Currently allows localhost dev servers. Tighten for production.

## Ports

- **Frontend Dev Server**: 5173 (Vite default)
- **Backend API**: 8000 (FastAPI default)
- **Ollama LLM Server**: Assumed running locally (default 11434)

## Dependencies to Keep Updated

**Critical**:
- `fastapi`: Web framework
- `langchain-ollama`, `langchain-core`: LLM orchestration
- `google-auth-oauthlib`, `google-api-python-client`: Google API access
- `python-multipart`: Form data parsing for file uploads

**Development**:
- `eslint`, `prettier`: Frontend code quality (optional but recommended)

## Common Issues

### "Cannot connect to backend"
- Backend not running: `make backend`
- Port 8000 in use: `lsof -i :8000` then kill process
- CORS issue: Check `allow_origins` in `server.py`

### OAuth login not working
- `GOOGLE_CLIENT_ID` or `GOOGLE_CLIENT_SECRET` not set in `.env`
- Redirect URI mismatch: Ensure `.env` matches Google Cloud Console
- Check browser console for 4xx errors

### Ollama LLM not responding
- Ollama service not running: Start with `ollama serve`
- Model not installed: `ollama pull tinyllama`
- Connection refused on port 11434

### Gmail/Calendar API errors
- User not authenticated: Must login via Google OAuth first
- Insufficient permissions: Re-authenticate (delete `google_tokens.json`)
- API not enabled: Enable Gmail/Calendar APIs in Google Cloud Console

## Vite-Specific Notes

- Hot Module Replacement (HMR) enabled by default
- JSX supported without explicit imports
- CSS modules not used; standard CSS files in component folders
- Build output in `frontend/dist/`
