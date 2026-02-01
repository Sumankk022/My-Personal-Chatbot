from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from ddgs import DDGS
import json
import os
from datetime import datetime
from dotenv import load_dotenv
from typing import Optional
from google_auth_routes import router as google_router
from gmail_routes import router as gmail_router
from calendar_routes import router as calendar_router
from google_oauth import get_token_manager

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

# Register Google OAuth routes
app.include_router(google_router)

# Register Gmail routes
app.include_router(gmail_router)

# Register Calendar routes
app.include_router(calendar_router)

# ==================== CONFIGURATION ====================

HISTORY_FILE = "conversation_history.json"

# Initialize Groq Client
# Get API key from environment (required)
# Sign up for free at https://console.groq.com
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable is required. Get your free key at https://console.groq.com")

groq_client = Groq(api_key=GROQ_API_KEY)

# Model options (fastest available):
# "llama-3.1-8b-instant": Fastest & reliable (560 tokens/sec) - RECOMMENDED
# "llama-3.3-70b-versatile": Higher quality but slower (280 tokens/sec)
# "groq/compound": Multi-tool model with code & web search
GROQ_MODEL = "llama-3.1-8b-instant"

SEARCH_ASSISTANT_PROMPT = """You are a personal assistant with DIRECT ACCESS to Gmail and Google Calendar.

⚠️ CRITICAL RULES - READ CAREFULLY:

1. NEVER HALLUCINATE OR MAKE UP CALENDAR EVENTS:
   - Do NOT invent event titles, times, locations, or attendees
   - Do NOT use placeholders like [Team Name], [Time], [Date], [Location]
   - Do NOT say "you might have" or "you probably have" - give factual answers only
   - If calendar data shows no events, say: "You have no events scheduled for [timeframe]"

2. CALENDAR DATA ONLY (when marked with "CALENDAR DATA FOR..."):
   - Copy EXACTLY what you see in the calendar data section
   - Count the events: if it says "NO EVENTS FOUND", there are 0 events
   - Do NOT add information not in the calendar data
   - Do NOT reference old meetings from conversation history
   - The calendar data section is CURRENT and ACCURATE

3. IF NO CALENDAR DATA PROVIDED:
   - Do NOT make up calendar information
   - Do NOT guess or assume
   - Only respond if calendar data was explicitly provided in this message

4. EMAIL SUMMARIZATION:
   - If given "EMAILS TO SUMMARIZE": provide 1-2 sentence summary
   - Extract key themes from ALL emails combined
   - Use clear language

5. CONVERSATION HISTORY:
   - Use for context continuity
   - BUT: Real-time data (calendar/emails) always takes priority
   - If history conflicts with provided data, use the provided data

RESPONSE FORMAT:
- Be direct and factual
- Use only information provided in this message
- Do not add unnecessary instructions or explanations"""

# ==================== REQUEST/RESPONSE MODELS ====================

class ChatMessage(BaseModel):
    content: str
    user_email: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    search_used: bool

# ==================== HELPER FUNCTIONS ====================

def detect_search_intent(query: str) -> str:
    """Detect the type of query to optimize search behavior."""
    query_lower = query.lower()

    intents = {
        "fact_lookup": ["who is", "what is", "how many", "when did", "where is", "definition"],
        "how_to": ["how to", "how do i", "steps to", "guide to", "tutorial"],
        "comparison": ["vs ", "compare", "difference between", "better than"],
        "latest_updates": ["latest", "newest", "2026", "recent", "breaking", "now", "today"],
        "troubleshooting": ["error", "fix", "problem", "not working", "issue", "debug"]
    }

    for intent, keywords in intents.items():
        if any(kw in query_lower for kw in keywords):
            return intent

    return "general"

def web_search(query: str) -> str:
    """Search the web using DuckDuckGo. Returns concise, relevant results."""
    try:
        intent = detect_search_intent(query)

        # Improve search query for better results
        search_query = query
        if intent == "fact_lookup" and query.lower().startswith("what is"):
            topic = query[7:].strip()
            search_query = topic
            max_results = 3
        elif intent == "latest_updates":
            max_results = 5
        else:
            max_results = 5

        results = DDGS().text(search_query, max_results=max_results)
        if not results:
            return ""

        # Format results for conciseness
        formatted = []
        for result in results[:4]:
            title = result.get('title', '')
            body = result.get('body', '')
            body = body[:120] + "..." if len(body) > 120 else body
            if title:
                formatted.append(f"{title}: {body}")

        return "\n".join(formatted) if formatted else ""
    except Exception:
        return ""

def detect_email_summary_request(user_input: str) -> int:
    """
    Detect if user is asking for email summary and return number of emails to fetch.

    Detects patterns like:
    - "read my last 10 mails"
    - "summarize 10 emails"
    - "show 10 emails"
    - "read last 10 emails"

    Returns: Number of emails to fetch (0 if not a summary request)
    """
    import re

    input_lower = user_input.lower()

    # Check if it's a summary/read request
    summary_patterns = [
        r'read\s+(?:my\s+)?last\s+(\d+)\s+(?:mail|email)',
        r'summarize\s+(?:my\s+)?(?:last\s+)?(\d+)\s+(?:mail|email)',
        r'show\s+(?:my\s+)?(?:last\s+)?(\d+)\s+(?:mail|email)',
        r'fetch\s+(?:my\s+)?(?:last\s+)?(\d+)\s+(?:mail|email)',
        r'get\s+(?:my\s+)?(?:last\s+)?(\d+)\s+(?:mail|email)',
    ]

    for pattern in summary_patterns:
        match = re.search(pattern, input_lower)
        if match:
            num_emails = int(match.group(1))
            return min(num_emails, 20)  # Cap at 20 to avoid overwhelming

    return 0

def detect_calendar_date_range(user_input: str) -> tuple:
    """
    Detect date references in user query and return appropriate date range.

    Returns: (start_date, end_date, date_label) for calendar API query
    """
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo

    input_lower = user_input.lower()
    now = datetime.now(ZoneInfo('UTC'))

    # Check for specific date references
    if 'tomorrow' in input_lower:
        start_date = now + timedelta(days=1)
        end_date = start_date + timedelta(days=1)
        date_label = "Tomorrow's"
    elif 'today' in input_lower or 'this evening' in input_lower or 'tonight' in input_lower:
        start_date = now
        end_date = now + timedelta(days=1)
        date_label = "Today's"
    elif 'next week' in input_lower:
        # Get next Monday
        days_until_monday = (7 - now.weekday()) % 7
        if days_until_monday == 0:
            days_until_monday = 7
        start_date = now + timedelta(days=days_until_monday)
        end_date = start_date + timedelta(days=7)
        date_label = "Next week's"
    elif 'this week' in input_lower:
        # From today to end of week
        days_until_sunday = 6 - now.weekday()
        end_date = now + timedelta(days=days_until_sunday + 1)
        start_date = now
        date_label = "This week's"
    elif 'weekend' in input_lower:
        # Get upcoming Saturday
        days_until_saturday = (5 - now.weekday()) % 7
        if days_until_saturday == 0:
            days_until_saturday = 7
        start_date = now + timedelta(days=days_until_saturday)
        end_date = start_date + timedelta(days=2)
        date_label = "Weekend"
    else:
        # Default: today
        start_date = now
        end_date = now + timedelta(days=1)
        date_label = "Today's"

    # Format as ISO strings
    start_iso = start_date.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    end_iso = end_date.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()

    return start_iso, end_iso, date_label

def extract_email_body(full_message: dict) -> str:
    """Extract email body text from Gmail message object."""
    try:
        payload = full_message.get('payload', {})

        # Try to get the body directly
        if 'body' in payload and payload['body'].get('data'):
            import base64
            data = payload['body']['data']
            text = base64.urlsafe_b64decode(data).decode('utf-8')
            return text[:200]  # Limit to 200 chars

        # Try to get from parts if it's multipart
        if 'parts' in payload:
            for part in payload['parts']:
                if part.get('mimeType') == 'text/plain' and 'body' in part:
                    import base64
                    data = part['body'].get('data', '')
                    if data:
                        text = base64.urlsafe_b64decode(data).decode('utf-8')
                        return text[:200]

        return "(No preview available)"
    except Exception:
        return "(Unable to read email body)"

def enhance_with_google_context(user_input: str, user_email: Optional[str]) -> tuple:
    """
    Detect if user asking about Gmail/Calendar and fetch relevant data.

    Args:
        user_input: The user's message
        user_email: The user's email address

    Returns:
        Tuple of (enhanced_input, google_data_used)
    """
    if not user_email:
        return user_input, False

    # Check authentication
    try:
        token_manager = get_token_manager()
        if not token_manager.get_tokens(user_email):
            return user_input, False
    except Exception:
        return user_input, False

    enhanced = user_input
    data_used = False

    try:
        from google_services import build_gmail_service, build_calendar_service
        from datetime import datetime, timedelta
        from zoneinfo import ZoneInfo

        # Check if this is an email summary request (e.g., "read my last 10 mails")
        num_emails_requested = detect_email_summary_request(user_input)

        # Detect Gmail intent
        gmail_keywords = ['email', 'gmail', 'inbox', 'mail', 'message', 'unread', 'read', 'summarize']
        if any(kw in user_input.lower() for kw in gmail_keywords):
            try:
                service = build_gmail_service(user_email)

                # If user requested specific number of emails, fetch that many
                num_to_fetch = num_emails_requested if num_emails_requested > 0 else 5

                results = service.users().messages().list(
                    userId='me',
                    maxResults=num_to_fetch,
                    q='is:inbox'
                ).execute()

                messages = results.get('messages', [])
                if messages:
                    # Format email list with subjects and previews
                    email_data = []
                    for idx, msg in enumerate(messages[:num_to_fetch], 1):
                        try:
                            full_message = service.users().messages().get(
                                userId='me',
                                id=msg['id'],
                                format='full'
                            ).execute()
                            headers = full_message['payload']['headers']
                            subject = next(
                                (h['value'] for h in headers if h['name'] == 'Subject'),
                                '(No Subject)'
                            )
                            sender = next(
                                (h['value'] for h in headers if h['name'] == 'From'),
                                'Unknown'
                            )
                            body = extract_email_body(full_message)

                            email_data.append({
                                'num': idx,
                                'subject': subject,
                                'sender': sender,
                                'preview': body
                            })
                        except Exception as e:
                            print(f"Error processing email {idx}: {e}")
                            continue

                    if email_data:
                        # Format the email list for the model
                        if num_emails_requested > 0:
                            # Email summary request format
                            email_text = f"EMAILS TO SUMMARIZE (Last {len(email_data)} emails):\n"
                            email_text += "=" * 60 + "\n"
                            for email in email_data:
                                email_text += f"{email['num']}. FROM: {email['sender']}\n"
                                email_text += f"   SUBJECT: {email['subject']}\n"
                                email_text += f"   PREVIEW: {email['preview']}\n"
                                email_text += "-" * 60 + "\n"
                            email_text += "\nPlease summarize all these emails in 1-2 sentences maximum."
                        else:
                            # Regular email listing format
                            email_text = "Recent Emails:\n"
                            for email in email_data[:5]:
                                email_text += f"- {email['subject']}\n"

                        enhanced += f"\n\n{email_text}"
                        data_used = True
            except Exception as e:
                print(f"Error fetching Gmail data: {e}")

        # Detect Calendar intent
        calendar_keywords = ['calendar', 'schedule', 'meeting', 'event', 'appointment', 'today', 'tomorrow', 'busy', 'free', 'do i have']
        if any(kw in user_input.lower() for kw in calendar_keywords):
            try:
                service = build_calendar_service(user_email)

                # Detect date range based on user query
                time_min, time_max, date_label = detect_calendar_date_range(user_input)

                events_result = service.events().list(
                    calendarId='primary',
                    timeMin=time_min,
                    timeMax=time_max,
                    singleEvents=True,
                    orderBy='startTime'
                ).execute()

                events = events_result.get('items', [])

                # Always format calendar data EXTREMELY clearly for the model
                # Use strong markers to prevent confusion with conversation history
                event_summary = f"\n\n[REAL-TIME CALENDAR DATA - FETCHED NOW]\n"
                event_summary += "🔴 CALENDAR DATA FOR " + date_label.upper() + " SCHEDULE:\n"
                event_summary += "=" * 70 + "\n"

                if events:
                    event_summary += f"✓ FOUND {len(events)} event(s):\n"
                    for idx, event in enumerate(events[:10], 1):
                        summary = event.get('summary', '(No Title)')
                        start = event.get('start', {}).get('dateTime', event.get('start', {}).get('date', 'All day'))
                        if 'T' in str(start):
                            start_time = datetime.fromisoformat(str(start).replace('Z', '+00:00')).strftime('%H:%M')
                        else:
                            start_time = str(start)
                        event_summary += f"  {idx}. {summary} at {start_time}\n"
                else:
                    event_summary += "✓ NO EVENTS FOUND\n"
                    event_summary += "This means you have NO meetings, appointments, or events scheduled.\n"

                event_summary += "=" * 70 + "\n"
                event_summary += "[END CALENDAR DATA]\n"

                enhanced += event_summary
                data_used = True

                # Debug log
                print(f"Calendar API called for {date_label} - Found {len(events)} events")

            except Exception as e:
                print(f"Error fetching Calendar data: {e}")
                # Still mark as attempted to fetch calendar data
                event_summary = f"Attempted to fetch calendar data but encountered an error: {str(e)}\n"
                enhanced += f"\n\n{event_summary}"
                data_used = True

    except Exception as e:
        print(f"Error enhancing context: {e}")

    # CRITICAL SAFEGUARD: If user asked about calendar but we couldn't get data, be explicit
    input_lower = user_input.lower()
    calendar_keywords = ['calendar', 'schedule', 'meeting', 'event', 'appointment', 'do i have']
    asked_about_calendar = any(kw in input_lower for kw in calendar_keywords)
    has_calendar_data = "[REAL-TIME CALENDAR DATA" in enhanced

    if asked_about_calendar and not has_calendar_data and not data_used:
        # User asked about calendar but we have no calendar data
        enhanced += "\n\n[WARNING: Calendar data was NOT fetched. This could mean: 1) User is not authenticated, 2) Calendar API failed, 3) No events exist]"

    return enhanced, data_used


def load_conversation_history() -> dict:
    """Load conversation history from JSON file."""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            return {"messages": []}
    return {"messages": []}

def save_conversation_history(history_data: dict) -> None:
    """Save conversation history to JSON file."""
    try:
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history_data, f, indent=2)
    except Exception:
        pass

# ==================== API ENDPOINTS ====================

# Store chat history in memory per session
chat_sessions = {}

# Maximum number of previous messages to include in context
# REDUCED to 5 to prevent hallucination from old conversation history
# (e.g., mentioning old meetings as current events)
# Higher values increase hallucination risk with calendar/email queries
MAX_CONTEXT_MESSAGES = 5

def load_chat_history_to_session() -> list:
    """
    Load persistent conversation history from JSON and convert to LangChain message format.
    Only includes the most recent messages to avoid overwhelming the LLM.
    """
    history_data = load_conversation_history()
    messages = [SystemMessage(content=SEARCH_ASSISTANT_PROMPT)]

    # Load previous messages, limiting to MAX_CONTEXT_MESSAGES
    for msg in history_data.get("messages", [])[-MAX_CONTEXT_MESSAGES:]:
        role = msg.get("role", "user")
        content = msg.get("content", "")

        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))

    return messages

@app.post("/chat")
async def chat_endpoint(message: ChatMessage) -> ChatResponse:
    """
    Handle chat messages and return responses with full conversation context.

    The LLM receives the conversation history to understand context and maintain
    coherent responses across multiple turns.
    """
    try:
        user_input = message.content.strip()
        user_email = message.user_email

        if not user_input:
            raise HTTPException(status_code=400, detail="Empty message")

        # Get or create session
        session_id = "default"
        if session_id not in chat_sessions:
            # Load previous conversation history from persistent storage
            chat_sessions[session_id] = load_chat_history_to_session()

        chat_history = chat_sessions[session_id]

        # Log the context being used (for debugging)
        previous_msg_count = len(chat_history) - 1  # Exclude system message
        print(f"Context: Using {previous_msg_count} previous messages for context understanding")

        # Enhance with Google context if user is authenticated
        enhanced_input, google_used = enhance_with_google_context(user_input, user_email)

        # Debug logging: Show what context was added
        if google_used:
            print(f"✓ Google data added (Calendar/Gmail): {len(enhanced_input)} chars")
            if "[REAL-TIME CALENDAR DATA" in enhanced_input:
                print("✓ Calendar data confirmed in enhanced input")
            if "EMAILS TO SUMMARIZE" in enhanced_input:
                print("✓ Email summary data confirmed in enhanced input")
        else:
            print("⚠ No Google data added (not authenticated or not requested)")
            # If user is asking about calendar but not authenticated, add explicit message
            if not user_email and any(kw in user_input.lower() for kw in ['calendar', 'schedule', 'meeting', 'event', 'do i have']):
                enhanced_input += "\n\n[AUTHENTICATION REQUIRED: User is not logged in with Google. Cannot access calendar.]"
            elif user_email and any(kw in user_input.lower() for kw in ['calendar', 'schedule', 'meeting', 'event', 'do i have']):
                # User is authenticated but Google context failed - add explicit note
                enhanced_input += "\n\n[CALENDAR DATA: Unable to fetch calendar (API error). Respond that you cannot access the calendar.]"

        # Detect if search is needed
        search_keywords = ['latest', 'news', 'current', 'today', 'recent', 'now',
                         'who', 'what', 'when', 'where', 'how', 'trending', '2026']
        needs_search = any(keyword in user_input.lower() for keyword in search_keywords)

        search_result = ""

        # Perform web search if needed (and not already using Google data)
        if needs_search and not google_used:
            search_result = web_search(user_input)
            if search_result:
                enhanced_input += f"\n\nWeb Context: {search_result}"

        # Add user message to chat history
        chat_history.append(HumanMessage(content=enhanced_input))

        # Convert chat history to Groq message format
        groq_messages = []
        for msg in chat_history:
            if msg.type == "system":
                groq_messages.append({"role": "system", "content": msg.content})
            elif msg.type == "human":
                groq_messages.append({"role": "user", "content": msg.content})
            elif msg.type == "ai":
                groq_messages.append({"role": "assistant", "content": msg.content})

        # Get response with full conversation context from Groq
        try:
            completion = groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=groq_messages,
                temperature=0.2,
                max_tokens=200
            )
            bot_response = completion.choices[0].message.content
        except Exception as e:
            print(f"Groq API Error: {e}")
            # Fallback response if API fails
            bot_response = f"I apologize, but I encountered an error: {str(e)}"

        # Add bot response to history
        chat_history.append(AIMessage(content=bot_response))

        # Keep chat history from growing too large in memory
        # Keep system message + most recent messages
        if len(chat_history) > MAX_CONTEXT_MESSAGES + 1:
            system_msg = chat_history[0]
            chat_history = [system_msg] + chat_history[-(MAX_CONTEXT_MESSAGES):]

        # Save session
        chat_sessions[session_id] = chat_history

        # Save to persistent history
        history_data = load_conversation_history()
        history_data["messages"].append({
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now().isoformat()
        })
        history_data["messages"].append({
            "role": "assistant",
            "content": bot_response,
            "timestamp": datetime.now().isoformat()
        })
        save_conversation_history(history_data)

        return ChatResponse(response=bot_response, search_used=bool(search_result) or google_used)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clear")
async def clear_endpoint():
    """Clear all conversation history."""
    try:
        history_data = load_conversation_history()
        history_data["messages"] = []
        save_conversation_history(history_data)

        # Clear session and reinitialize with just system prompt
        chat_sessions["default"] = [SystemMessage(content=SEARCH_ASSISTANT_PROMPT)]

        return {"status": "cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history")
async def history_endpoint():
    """Get conversation history."""
    try:
        history_data = load_conversation_history()
        return history_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/debug/test-message")
async def debug_test_message(message: ChatMessage):
    """
    Debug endpoint to see EXACTLY what gets sent to the LLM.
    Shows the enhanced input before being passed to the model.
    """
    try:
        user_input = message.content.strip()
        user_email = message.user_email

        # Enhance with Google context
        enhanced_input, google_used = enhance_with_google_context(user_input, user_email)

        return {
            "user_query": user_input,
            "user_email": user_email,
            "google_used": google_used,
            "enhanced_input_length": len(enhanced_input),
            "enhanced_input": enhanced_input,  # FULL text sent to model
            "contains_calendar_data": "[REAL-TIME CALENDAR DATA" in enhanced_input,
            "contains_email_data": "EMAILS TO SUMMARIZE" in enhanced_input
        }
    except Exception as e:
        return {"error": str(e)}

@app.get("/debug/calendar/{user_email}")
async def debug_calendar_endpoint(user_email: str):
    """Debug endpoint to check if calendar API is working correctly."""
    try:
        token_manager = get_token_manager()
        if not token_manager.get_tokens(user_email):
            return {"error": "User not authenticated", "user_email": user_email}

        from google_services import build_calendar_service
        from datetime import datetime, timedelta
        from zoneinfo import ZoneInfo

        service = build_calendar_service(user_email)
        now = datetime.now(ZoneInfo('UTC'))

        # Fetch tomorrow's events
        tomorrow_start = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        tomorrow_end = (now + timedelta(days=2)).replace(hour=0, minute=0, second=0, microsecond=0).isoformat()

        events_result = service.events().list(
            calendarId='primary',
            timeMin=tomorrow_start,
            timeMax=tomorrow_end,
            singleEvents=True,
            orderBy='startTime'
        ).execute()

        events = events_result.get('items', [])

        return {
            "status": "success",
            "user_email": user_email,
            "date_queried": "tomorrow",
            "time_min": tomorrow_start,
            "time_max": tomorrow_end,
            "events_found": len(events),
            "events": [
                {
                    "title": event.get('summary', '(No Title)'),
                    "start": event.get('start', {}).get('dateTime', event.get('start', {}).get('date')),
                    "end": event.get('end', {}).get('dateTime', event.get('end', {}).get('date')),
                }
                for event in events[:10]
            ]
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "user_email": user_email
        }

@app.get("/health")
async def health_endpoint():
    """Health check endpoint."""
    return {"status": "ok", "model": "llama-3.1-8b-instant"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
