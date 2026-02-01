# ⚡ Lightweight AI Search Assistant

A fast, concise AI chatbot that searches the web for real-time information and provides factual, direct answers.

## Features

✅ **Ultra-Fast Responses** - Optimized for speed with concise answers
✅ **Web Search Integration** - Uses DuckDuckGo for real-time information
✅ **Smart Intent Detection** - Detects query type (fact lookup, how-to, comparisons, latest updates, troubleshooting)
✅ **Conversation History** - Saves chat history to `conversation_history.json`
✅ **Multiple Query Types**:
  - Fact lookups: "What is Python?"
  - How-to guides: "How to install npm?"
  - Latest news: "Latest AI news 2026"
  - Comparisons: "React vs Vue"
  - Problem solving: "Fix npm install error"

## Installation

1. Virtual environment is already set up in `.venv/`
2. Dependencies are installed (langchain-ollama, ddgs, langchain-core)

## Usage

Start the bot:
```bash
./.venv/bin/python main.py
```

### Example Queries

```
You: who is Elon Musk
Assistant: Elon Musk is a prominent tech entrepreneur... [concise facts and details]

You: what is Python
Assistant: Python is a programming language... [brief answer with key facts]

You: how to install Node.js
Assistant: [Step-by-step concise guide]

You: latest AI developments 2026
Assistant: [Recent news and updates]
```

### Commands

- `/clear` - Clear conversation history
- `/help` - Show available commands
- `exit` or `quit` - Exit the bot

## Configuration

**LLM Settings** (main.py, lines 14-20):
- Model: `tinyllama` (lightweight, runs locally)
- Temperature: `0.2` (factual consistency)
- Token prediction: `200` (concise responses)

**Search Behavior**:
- Auto-detects query intent
- Limits search results based on query type
- Prioritizes official docs, trusted sources

## Architecture

```
User Input
    ↓
Query Intent Detection
    ↓
Web Search (if needed)
    ↓
LLM Processing (with search context)
    ↓
Response Formatting
    ↓
Conversation History Save
```

## Key Functions

- `web_search(query)` - Searches the web and extracts relevant information
- `detect_search_intent(query)` - Identifies query type for optimized search
- `format_response(response)` - Post-processes output for clarity
- `load_conversation_history()` - Loads previous conversations
- `save_conversation_history()` - Persists chat history

## Response Characteristics

- **Direct**: Answers the question first
- **Concise**: Typically 2-3 short paragraphs max
- **Factual**: Based on web search results
- **Fast**: Low token prediction for speed

## Files

- `main.py` - Main application
- `requirements.txt` - Python dependencies
- `conversation_history.json` - Chat history (auto-generated)
- `.venv/` - Python virtual environment

## Notes

- The bot searches the web automatically for queries containing keywords like: "latest", "news", "how to", "what is", "who", "where", "when", "current", "today", "2026"
- Conversation history is saved automatically when you exit
- The assistant prioritizes speed and accuracy over verbose explanations
