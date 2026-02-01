import React from 'react'
import './Message.css'

function Message({ message }) {
  const isAssistant = message.role === 'assistant'
  const timestamp = new Date(message.timestamp)
  const timeString = timestamp.toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit'
  })

  return (
    <div className={`message ${isAssistant ? 'assistant-message' : 'user-message'}`}>
      <div className="message-content">
        <p>{message.content}</p>
        {isAssistant && message.searchUsed && (
          <span className="search-badge">🔍 Web Search</span>
        )}
      </div>
      <span className="message-time">{timeString}</span>
    </div>
  )
}

export default Message
