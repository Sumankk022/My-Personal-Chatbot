import React from 'react'
import Message from './Message'
import './ChatWindow.css'

function ChatWindow({ messages, loading, error, messagesEndRef }) {
  return (
    <div className="chat-window">
      {messages.length === 0 && !error && (
        <div className="empty-state">
          <h2>Welcome to Search Assistant</h2>
          <p>Ask me anything and I'll search the web for you.</p>
          <div className="example-queries">
            <p className="example-label">Try asking:</p>
            <ul>
              <li>"What is machine learning?"</li>
              <li>"How to install Node.js?"</li>
              <li>"Latest AI news 2026"</li>
            </ul>
          </div>
        </div>
      )}

      {error && (
        <div className="error-message">
          <span>⚠️ {error}</span>
        </div>
      )}

      <div className="messages-container">
        {messages.map((message) => (
          <Message key={message.id} message={message} />
        ))}

        {loading && (
          <div className="message assistant-message">
            <div className="message-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
      </div>

      <div ref={messagesEndRef} />
    </div>
  )
}

export default ChatWindow
