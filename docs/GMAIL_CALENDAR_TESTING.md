# Gmail and Calendar Integration - Quick Testing Guide

## Start Backend

```bash
cd /Users/sumankk/Desktop/MyProject/MyPersonalChatbot
source .venv/bin/activate
python3 server.py
```

Expected output:
```
INFO:     Started server process [PID]
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Start Frontend

In a new terminal:
```bash
cd /Users/sumankk/Desktop/MyProject/MyPersonalChatbot/frontend
npm run dev
```

Expected output:
```
  VITE v... ready in ... ms

  ➜  Local:   http://localhost:5173/
```

## Test 1: Check Backend Health

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status":"ok","model":"tinyllama"}
```

## Test 2: Check OAuth Status (No Auth Yet)

```bash
curl http://localhost:8000/auth/google/status
```

Expected response:
```json
{"authenticated":false,"users":[],"count":0}
```

## Test 3: Frontend Testing

1. Open browser to `http://localhost:5173`
2. Click **"🔐 Login with Google"** button in header
3. You'll be redirected to Google login
4. Select your Google account and grant permissions
5. You should be redirected back to the app with your email shown

## Test 4: Check OAuth Status After Login

```bash
curl http://localhost:8000/auth/google/status
```

Expected response (with your email):
```json
{"authenticated":true,"users":["your-email@gmail.com"],"count":1}
```

## Test 5: Fetch Recent Emails

Replace `YOUR_EMAIL@gmail.com` with your actual email:

```bash
curl http://localhost:8000/gmail/YOUR_EMAIL@gmail.com/messages
```

Expected response:
```json
{
  "emails": [
    {
      "from": "sender@example.com",
      "subject": "Email subject",
      "snippet": "Email preview...",
      "date": "2026-01-31"
    }
  ],
  "total": 10
}
```

## Test 6: Get Unread Count

```bash
curl http://localhost:8000/gmail/YOUR_EMAIL@gmail.com/unread-count
```

Expected response:
```json
{"unread_count": 5, "email": "YOUR_EMAIL@gmail.com"}
```

## Test 7: Fetch Today's Calendar Events

```bash
curl http://localhost:8000/calendar/YOUR_EMAIL@gmail.com/events/today
```

Expected response:
```json
{
  "events": [
    {
      "summary": "Event name",
      "start": "14:00",
      "end": "15:00",
      "location": "Location or empty"
    }
  ],
  "total": 3,
  "date": "2026-01-31"
}
```

## Test 8: Get Upcoming Events

```bash
curl http://localhost:8000/calendar/YOUR_EMAIL@gmail.com/events/upcoming?days=7
```

Expected response:
```json
{
  "events": [
    {
      "summary": "Event name",
      "start": "2026-01-31 14:00",
      "end": "2026-01-31 15:00",
      "location": "Location"
    }
  ],
  "total": 5,
  "days_ahead": 7
}
```

## Test 9: Chat with Gmail Context

Send a chat message asking about emails. Replace with your email:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "content": "what emails do I have?",
    "user_email": "YOUR_EMAIL@gmail.com"
  }'
```

Expected response:
```json
{
  "response": "You have [N] recent emails. Recent emails:\n- From: ... - Subject: ...\n- From: ...",
  "search_used": true
}
```

## Test 10: Chat with Calendar Context

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "content": "what is on my schedule today?",
    "user_email": "YOUR_EMAIL@gmail.com"
  }'
```

Expected response:
```json
{
  "response": "Based on your calendar, today you have: [events listed]",
  "search_used": true
}
```

## Test 11: Frontend Chat Testing

1. In browser (http://localhost:5173), you should see "📧 YOUR_EMAIL@gmail.com" in header
2. In chat, try asking:
   - "What emails do I have?"
   - "Show me my recent emails"
   - "What's on my schedule today?"
   - "Do I have any meetings?"
3. Bot should fetch and display your actual Gmail/Calendar data

## Test 12: Logout

1. In header, click on your email address
2. Click "Logout" button
3. Email should disappear from header
4. Try Test 5 again - should get "Not authenticated" error

## Expected Error Scenarios

### 1. Not Authenticated
Request:
```bash
curl http://localhost:8000/gmail/unknown-email@gmail.com/messages
```

Response (404):
```json
{"detail":"Not authenticated: No tokens found for unknown-email@gmail.com"}
```

### 2. Invalid Email Format
Response (422):
```json
{"detail":[{"loc":["path","email"],"msg":"value is not a valid email address"}]}
```

## Troubleshooting

### "Cannot connect to backend"
- Check backend is running on port 8000
- Check CORS is enabled in server.py
- Try: `curl http://localhost:8000/health`

### OAuth login page doesn't load
- Check Google OAuth credentials in .env
- Check GOOGLE_REDIRECT_URI is correct
- Verify client ID and secret are valid

### "No emails found" or "No events found"
- Check your Gmail inbox has messages
- Check your Google Calendar has events
- Try different date ranges
- Check scopes include `gmail.readonly` and `calendar.readonly`

### Token refresh errors
- Check ENCRYPTION_KEY is set correctly
- Check `google_tokens.json` has valid encrypted data
- Try logging out and logging back in

### Slow responses
- Gmail/Calendar API calls take 1-2 seconds
- Multiple email/event fetches can be slow
- Consider reducing limit parameter

## Performance Tips

1. **Reduce email/event limit** for faster responses:
   - Use `limit=3` instead of default 10
   - Use `days=3` instead of default 7

2. **Cache results** for repeated queries:
   - Same question asked twice doesn't need fresh API call

3. **Disable context enhancement** for testing chat:
   - Pass `user_email: null` to avoid Google API calls

## Success Criteria

✅ All curl commands return expected JSON responses
✅ Frontend shows login/logout buttons correctly
✅ Chat fetches and displays actual email/calendar data
✅ No errors in browser console
✅ Backend logs show successful API calls
✅ Logout properly removes tokens

## Next Steps

After successful testing:
1. Create commit with: `git add -A && git commit -m "Add Gmail and Calendar integration"`
2. Test in production-like environment
3. Consider adding more features (search, filters, etc.)
4. Monitor token refresh behavior
