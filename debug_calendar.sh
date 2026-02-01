#!/bin/bash

# Calendar Hallucination Debug Script
# This script helps identify why the model is hallucinating calendar data

echo "╔════════════════════════════════════════════════════════╗"
echo "║     Calendar Hallucination Debug Script                ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

# Check if email is provided
if [ -z "$1" ]; then
    echo "❌ Please provide your email address"
    echo "Usage: ./debug_calendar.sh your-email@gmail.com"
    exit 1
fi

EMAIL=$1
echo "Testing with email: $EMAIL"
echo ""

# Test 1: Check if calendar API works
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "TEST 1: Calendar API Access"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Running: curl http://localhost:8000/debug/calendar/$EMAIL"
echo ""

CALENDAR_RESPONSE=$(curl -s http://localhost:8000/debug/calendar/$EMAIL)
echo "$CALENDAR_RESPONSE" | jq '.' 2>/dev/null || echo "$CALENDAR_RESPONSE"

EVENTS_FOUND=$(echo "$CALENDAR_RESPONSE" | jq '.events_found' 2>/dev/null || echo "unknown")

if [ "$EVENTS_FOUND" = "0" ]; then
    echo ""
    echo "✓ Calendar API returned 0 events (calendar is empty)"
elif [ "$EVENTS_FOUND" = "unknown" ]; then
    echo ""
    echo "❌ Could not parse response - backend might not be running"
    exit 1
else
    echo ""
    echo "⚠ Calendar API returned $EVENTS_FOUND events"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "TEST 2: What Does Model Actually Receive?"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Sending query: 'Do I have anything in my google calendar for tomorrow?'"
echo "With email: $EMAIL"
echo ""

TEST_RESPONSE=$(curl -s -X POST http://localhost:8000/debug/test-message \
  -H "Content-Type: application/json" \
  -d "{
    \"content\": \"Do I have anything in my google calendar for tomorrow?\",
    \"user_email\": \"$EMAIL\"
  }")

echo "Response:"
echo "$TEST_RESPONSE" | jq '.' 2>/dev/null || echo "$TEST_RESPONSE"

echo ""
echo "Analysis:"

CONTAINS_CALENDAR=$(echo "$TEST_RESPONSE" | jq '.contains_calendar_data' 2>/dev/null)
GOOGLE_USED=$(echo "$TEST_RESPONSE" | jq '.google_used' 2>/dev/null)

if [ "$CONTAINS_CALENDAR" = "true" ]; then
    echo "✓ Calendar data IS being included in the message to the model"
    echo ""
    echo "The enhanced input contains:"
    echo "$TEST_RESPONSE" | jq -r '.enhanced_input' 2>/dev/null | head -30
    echo "..."
else
    echo "❌ Calendar data is NOT being included!"
    echo "This means the model has no real data and is hallucinating."
    echo ""
    echo "Possible causes:"
    echo "  1. User ($EMAIL) is not authenticated with Google"
    echo "  2. Calendar API failed (check backend logs)"
    echo "  3. Google authentication needs to be refreshed"
    echo ""
    echo "Full enhanced input sent to model:"
    echo "$TEST_RESPONSE" | jq -r '.enhanced_input' 2>/dev/null
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "NEXT STEPS:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ "$CONTAINS_CALENDAR" = "true" ] && [ "$EVENTS_FOUND" = "0" ]; then
    echo "✓ Calendar data IS being sent correctly"
    echo "✓ Your calendar IS empty (0 events for tomorrow)"
    echo ""
    echo "The problem is: The model is IGNORING the calendar data"
    echo ""
    echo "SOLUTION:"
    echo "  1. Clear history: curl -X POST http://localhost:8000/clear"
    echo "  2. Reduce context: Edit server.py, change MAX_CONTEXT_MESSAGES from 5 to 2"
    echo "  3. Restart: make backend"
    echo "  4. Ask again: 'Do I have anything in my google calendar for tomorrow?'"
elif [ "$CONTAINS_CALENDAR" = "false" ]; then
    echo "❌ Calendar data is NOT being sent to the model"
    echo ""
    echo "SOLUTION:"
    echo "  1. Make sure you're logged in with Google (see green email in header)"
    echo "  2. Logout and login again"
    echo "  3. Try the debug script again"
    echo "  4. Check backend logs: make backend (look for error messages)"
else
    echo "⚠ Could not determine status"
fi

echo ""
