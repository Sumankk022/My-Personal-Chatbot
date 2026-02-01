import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const chatAPI = {
  sendMessage: async (content, userEmail = null) => {
    try {
      const response = await api.post('/chat', {
        content,
        user_email: userEmail
      })
      return response.data
    } catch (error) {
      console.error('Chat error:', error)
      throw error
    }
  },

  getHistory: async () => {
    try {
      const response = await api.get('/history')
      return response.data
    } catch (error) {
      console.error('History error:', error)
      throw error
    }
  },

  clearHistory: async () => {
    try {
      const response = await api.post('/clear')
      return response.data
    } catch (error) {
      console.error('Clear error:', error)
      throw error
    }
  },

  healthCheck: async () => {
    try {
      const response = await api.get('/health')
      return response.data
    } catch (error) {
      console.error('Health check error:', error)
      throw error
    }
  },
}

export const googleAPI = {
  checkStatus: async () => {
    try {
      const response = await api.get('/auth/google/status')
      return response.data
    } catch (error) {
      console.error('Google status error:', error)
      throw error
    }
  },

  verifyToken: async (email) => {
    try {
      const response = await api.get(`/auth/google/verify/${email}`)
      return response.data
    } catch (error) {
      console.error('Token verification error:', error)
      throw error
    }
  },

  initiateLogin: () => {
    window.location.href = 'http://localhost:8000/auth/google/login'
  },

  logout: async (email) => {
    try {
      const response = await api.post('/auth/google/logout', { email })
      return response.data
    } catch (error) {
      console.error('Logout error:', error)
      throw error
    }
  },

  getUserInfo: async (email) => {
    try {
      const response = await api.get(`/auth/google/user-info/${email}`)
      return response.data
    } catch (error) {
      console.error('User info error:', error)
      throw error
    }
  },
}

export default api
