import React from 'react'
import './Header.css'

function Header({ onClearHistory, isAuthenticated, userEmail, onGoogleLogin, onGoogleLogout }) {
  return (
    <header className="header">
      <div className="header-content">
        <div className="header-title">
          <h1>⚡ Search Assistant</h1>
          <p className="header-subtitle">Ultra-fast AI with web search and Gmail/Calendar access</p>
        </div>
        <div className="header-buttons">
          {isAuthenticated ? (
            <>
              <span className="user-info">📧 {userEmail}</span>
              <button
                className="logout-btn"
                onClick={onGoogleLogout}
                title="Logout from Google"
              >
                Logout
              </button>
            </>
          ) : (
            <button
              className="google-login-btn"
              onClick={onGoogleLogin}
              title="Login with Google to access Gmail and Calendar"
            >
              🔐 Login with Google
            </button>
          )}
          <button
            className="clear-btn"
            onClick={onClearHistory}
            title="Clear conversation history"
          >
            Clear History
          </button>
        </div>
      </div>
    </header>
  )
}

export default Header
