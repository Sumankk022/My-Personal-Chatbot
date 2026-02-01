import React, { useState, useEffect, useRef } from 'react'
import { chatAPI, googleAPI } from './api'
import ChatWindow from './components/ChatWindow'
import InputArea from './components/InputArea'
import Header from './components/Header'
import './App.css'

function App() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [searchUsed, setSearchUsed] = useState(false)
  const [userEmail, setUserEmail] = useState(null)
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    // Check OAuth status and load history on mount
    checkOAuthStatus()
    loadHistory()
    checkHealth()
  }, [])

  // Check for OAuth callback
  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    if (params.has('email')) {
      const email = params.get('email')
      setUserEmail(email)
      setIsAuthenticated(true)
      // Clean up URL
      window.history.replaceState({}, document.title, window.location.pathname)
    }
  }, [])

  const checkOAuthStatus = async () => {
    try {
      const status = await googleAPI.checkStatus()
      if (status.users && status.users.length > 0) {
        setUserEmail(status.users[0])
        setIsAuthenticated(true)
      }
    } catch (err) {
      console.error('Failed to check OAuth status:', err)
    }
  }

  const checkHealth = async () => {
    try {
      await chatAPI.healthCheck()
    } catch (err) {
      setError('Cannot connect to backend. Make sure the server is running on port 8000.')
    }
  }

  const loadHistory = async () => {
    try {
      const history = await chatAPI.getHistory()
      if (history.messages && history.messages.length > 0) {
        const formattedMessages = history.messages.map((msg, index) => ({
          id: index,
          role: msg.role,
          content: msg.content,
          timestamp: msg.timestamp,
          searchUsed: false
        }))
        setMessages(formattedMessages)
      }
    } catch (err) {
      console.error('Failed to load history:', err)
    }
  }

  const handleSendMessage = async (content) => {
    if (!content.trim()) return

    // Add user message
    const userMessage = {
      id: messages.length,
      role: 'user',
      content: content.trim(),
      timestamp: new Date().toISOString(),
      searchUsed: false
    }
    setMessages([...messages, userMessage])
    setLoading(true)
    setError(null)

    try {
      const response = await chatAPI.sendMessage(content, userEmail)
      const assistantMessage = {
        id: messages.length + 1,
        role: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
        searchUsed: response.search_used
      }
      setMessages(prev => [...prev, assistantMessage])
      setSearchUsed(response.search_used)
    } catch (err) {
      setError('Failed to get response. Please try again.')
      console.error('Error:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleClearHistory = async () => {
    try {
      await chatAPI.clearHistory()
      setMessages([])
      setError(null)
    } catch (err) {
      setError('Failed to clear history')
      console.error('Error:', err)
    }
  }

  const handleGoogleLogin = () => {
    googleAPI.initiateLogin()
  }

  const handleGoogleLogout = async () => {
    if (userEmail) {
      try {
        await googleAPI.logout(userEmail)
        setUserEmail(null)
        setIsAuthenticated(false)
      } catch (err) {
        setError('Failed to logout')
        console.error('Error:', err)
      }
    }
  }

  return (
    <div className="app">
      <Header
        onClearHistory={handleClearHistory}
        isAuthenticated={isAuthenticated}
        userEmail={userEmail}
        onGoogleLogin={handleGoogleLogin}
        onGoogleLogout={handleGoogleLogout}
      />

      <div className="app-container">
        <ChatWindow
          messages={messages}
          loading={loading}
          error={error}
          messagesEndRef={messagesEndRef}
        />
        <InputArea
          onSendMessage={handleSendMessage}
          disabled={loading}
        />
      </div>
    </div>
  )
}

export default App
