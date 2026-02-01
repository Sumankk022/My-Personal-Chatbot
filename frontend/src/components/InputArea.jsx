import React, { useState } from 'react'
import './InputArea.css'

function InputArea({ onSendMessage, disabled }) {
  const [input, setInput] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (input.trim() && !disabled) {
      onSendMessage(input)
      setInput('')
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !disabled) {
      handleSubmit(e)
    }
  }

  return (
    <div className="input-area">
      <form onSubmit={handleSubmit} className="input-form">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask me anything... (Shift+Enter for new line)"
          disabled={disabled}
          className="input-field"
          rows="1"
        />
        <button
          type="submit"
          disabled={disabled || !input.trim()}
          className="send-btn"
          title="Send message (Enter)"
        >
          {disabled ? '⏳' : '→'}
        </button>
      </form>
      <p className="input-hint">
        💡 Ask questions, search for information, or get explanations
      </p>
    </div>
  )
}

export default InputArea
