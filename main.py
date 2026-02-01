from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from ddgs import DDGS
import json
import os
from datetime import datetime
import re

# ==================== CONFIGURATION ====================

HISTORY_FILE = "conversation_history.json"

# Initialize LLM with speed-optimized parameters
llm = ChatOllama(
    model="mistral",
    temperature=0.2,  # Very low for consistent, instruction-following responses
    num_predict=200,  # Keep responses brief
    top_k=10,
    top_p=0.8
)

# ==================== LIGHTWEIGHT SEARCH ASSISTANT PROMPT ====================

SEARCH_ASSISTANT_PROMPT = """You are a concise search assistant. Answer questions briefly and directly.
Provide key facts in a bullet-point format when possible. Keep responses short and factual."""

# ==================== CONVERSATION HISTORY ====================

def load_conversation_history() -> dict:
    """Load conversation history from JSON file."""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            return {"messages": []}
    return {"messages": []}

def save_conversation_history(history_data: dict) -> None:
    """Save conversation history to JSON file."""
    try:
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history_data, f, indent=2)
    except Exception as e:
        pass  # Fail silently for speed

# ==================== INTELLIGENT SEARCH ====================

def detect_search_intent(query: str) -> str:
    """Detect the type of query to optimize search behavior."""
    query_lower = query.lower()

    # Intent detection keywords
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
            # Extract the topic from "what is [topic]"
            topic = query[7:].strip()
            search_query = topic  # Search just the topic
            max_results = 3
        elif intent == "latest_updates":
            max_results = 5
        else:
            max_results = 5

        results = DDGS().text(search_query, max_results=max_results)
        if not results:
            return ""  # Fail silently if no results

        # Format results for conciseness
        formatted = []
        for result in results[:4]:  # Limit to top 4 results
            title = result.get('title', '')
            body = result.get('body', '')
            # Truncate body to first 120 chars for speed
            body = body[:120] + "..." if len(body) > 120 else body
            if title:  # Only include if there's a title
                formatted.append(f"{title}: {body}")

        return "\n".join(formatted) if formatted else ""
    except Exception:
        return ""  # Fail silently

# ==================== SPECIAL COMMANDS ====================

def format_response(response: str) -> str:
    """Post-process response to ensure concise format."""
    # Remove meta-commentary like "Question:", "Context:", "Answer:"
    cleaned = response.strip()

    # Remove common prefixes
    for prefix in ["Question:", "Answer:", "Context:", "Key Points:", "Key facts:",
                  "Sure!", "Sure.", "Yes.", "Certainly.", "Here", "Here's"]:
        if cleaned.lower().startswith(prefix.lower()):
            cleaned = cleaned[len(prefix):].strip()

    # Split into sentences and paragraphs
    lines = cleaned.split('\n')

    # Process lines to create formatted output
    result = []
    current_para = ""

    for line in lines:
        line = line.strip()
        if not line:
            if current_para:
                result.append(current_para)
                current_para = ""
            continue

        # Combine short lines into paragraph
        if len(line) < 100:
            if current_para:
                current_para += " " + line
            else:
                current_para = line
        else:
            if current_para:
                result.append(current_para)
            result.append(line)
            current_para = ""

    if current_para:
        result.append(current_para)

    # Limit output and add some structure
    output_lines = result[:3]  # Keep top 3 sections
    return "\n".join(output_lines)

def handle_special_commands(command: str, history_data: dict) -> tuple[bool, str]:
    """Handle special commands like /clear, /help."""
    if command == "/clear":
        history_data["messages"] = []
        save_conversation_history(history_data)
        return True, "Conversation cleared."

    elif command == "/help":
        return True, """Commands:
/clear - Clear conversation history
/help  - Show this message
Type 'exit' to quit."""

    return False, ""

# ==================== MAIN APPLICATION ====================

def main():
    print("\n" + "="*60)
    print("⚡ LIGHTWEIGHT AI SEARCH ASSISTANT ⚡")
    print("="*60)
    print("Speed-optimized search & factual queries")
    print("Type '/help' for commands or 'exit' to quit")
    print("="*60 + "\n")

    # Load history
    history_data = load_conversation_history()

    # Chat history for the model
    chat_history = []
    chat_history.append(SystemMessage(content=SEARCH_ASSISTANT_PROMPT))

    # Main conversation loop
    while True:
        user_input = input("You: ").strip()

        # Exit condition
        if user_input.lower() in ['exit', 'quit']:
            save_conversation_history(history_data)
            break

        # Skip empty inputs
        if not user_input:
            continue

        # Handle special commands
        is_command, command_response = handle_special_commands(user_input, history_data)
        if is_command:
            print(f"Assistant: {command_response}\n")
            continue

        try:
            # Detect if search is needed
            search_keywords = ['latest', 'news', 'current', 'today', 'recent', 'now',
                             'who', 'what', 'when', 'where', 'how', 'trending', '2026']
            needs_search = any(keyword in user_input.lower() for keyword in search_keywords)

            search_result = ""
            enhanced_input = user_input

            # Perform web search if needed
            if needs_search:
                print("Assistant: Searching...", end="\r")
                search_result = web_search(user_input)
                if search_result:
                    # Include search context as a natural part of the question
                    enhanced_input = f"{user_input}\n\nContext: {search_result}"

            # Add user message to chat history
            chat_history.append(HumanMessage(content=enhanced_input))

            # Get response
            response = llm.invoke(chat_history)
            bot_response = response.content

            # Format the response
            bot_response = format_response(bot_response)

            # Add bot response to history
            chat_history.append(AIMessage(content=bot_response))

            # Clear search indicator
            if search_result:
                print("                    ")

            print(f"Assistant: {bot_response}\n")

            # Save to history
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

        except Exception as e:
            print(f"Assistant: Error occurred. Please try again.\n")

if __name__ == "__main__":
    main()