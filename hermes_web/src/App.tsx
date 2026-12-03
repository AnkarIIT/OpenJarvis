import React, { useState, useEffect } from "react"
import { BrowserRouter as Router, Routes, Route, Link, useNavigate } from "react-router-dom"
import axios from "axios"

import "./styles.css"

// Import components
import ChatPage from "./pages/ChatPage"
import LoginPage from "./pages/LoginPage"
import DashboardPage from "./pages/DashboardPage"
import ModelPicker from "./components/ModelPicker"
import ToolsetSelector from "./components/ToolsetSelector"
import ProfileSwitcher from "./components/ProfileSwitcher"

function App() {
  const [user, setUser] = useState(null)
  const [sessionId, setSessionId] = useState(null)
  const [loading, setLoading] = useState(true)

  // Check auth status on mount
  useEffect(() => {
    checkAuth()
  }, [])

  const checkAuth = async () => {
    try {
      const response = await axios.get("/api/auth/me", { withCredentials: true })
      setUser(response.data)
      setSessionId(response.data?.session_id)
    } catch (error) {
      // Not authenticated, redirect to login
      setUser(null)
      setSessionId(null)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center">Loading...</div>
  }

  if (!user) {
    return <LoginPage />
  }

  return (
    <Router>
      <div className="min-h-screen bg-secondary-50 text-secondary-900">
        <nav className="border-b border-secondary-200 bg-white shadow-sm">
          <div className="max-w-7xl mx-auto flex items-center justify-between px-6 py-4">
            <Link to="/" className="text-2xl font-bold text-primary-600">
              Hermes AI
            </Link>
            
            <div className="flex items-center gap-4">
              <span className="text-sm text-secondary-500">
                Welcome, {user.username}
              </span>
              
              <button
                onClick={() => {
                  // Logout
                  axios.post("/api/auth/logout", {}, { withCredentials: true })
                    .then(() => {
                      setUser(null)
                      setSessionId(null)
                      window.location.href = "/login"
                    })
                }
                className="px-4 py-2 text-sm text-white bg-primary-600 rounded hover:bg-primary-700"
              >
                Sign Out
              </button>
            </div>
          </div>
        </nav>

        <main className="max-w-7xl mx-auto p-6">
          <Routes>
            <Route path="/" element={<DashboardPage />}>
              <Route index element={<ChatPage />} />
            </Route>
            <Route path="/chat" element={<ChatPage />} />
            <Route path="/models" element={<ModelPicker />} />
            <Route path="/toolsets" element={<ToolsetSelector />} />
            <Route path="/profile" element={<ProfileSwitcher />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App