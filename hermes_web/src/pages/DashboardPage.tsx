import React, { useEffect, useState } from "react"
import axios from "axios"

export default function DashboardPage() {
  const [stats, setStats] = useState<any>(null)
  const [recentChats, setRecentChats] = useState<any[]>([])
  const [isLoading, setIsLoading] = useState(true)

  // Fetch dashboard data
  useEffect(() => {
    axios.get("/api/health", { withCredentials: true })
      .then(response => {
        setStats(response.data)
      })
      .catch(err => {
        console.error("Failed to load health:", err)
      })

    axios.get("/api/recent-chats", { withCredentials: true })
      .then(response => {
        setRecentChats(response.data.chats || [])
      })
      .catch(err => {
        console.error("Failed to load recent chats:", err)
      })

    setIsLoading(false)
  }, [])

  if (isLoading) {
    return (
      <div className="p-8">
        <div className="animated-loader" />
        <p className="mt-4 text-secondary-600">Loading dashboard...</p>
      </div>
    )
  }

  return (
    <div className="p-6">
      <h2 className="text-xl font-bold mb-6">Dashboard</h2>
      
      {/* Stats Cards */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          {/* API Calls Card */}
          <div className="rounded-lg border p-4 hover:bg-primary-100 transition-colors">
            <div className="text-2xl font-bold text-primary-600">{stats.active_sessions || 0}</div>
            <div className="text-secondary-600 mt-1">Active Sessions</div>
          </div>
          
          {/* Models Card */}
          <div className="rounded-lg border p-4 hover:bg-primary-100 transition-colors">
            <div className="text-2xl font-bold text-primary-600">0</div>
            <div className="text-secondary-600 mt-1">Models Configured</div>
          </div>
          
          {/* Tools Card */}
          <div className="rounded-lg border p-4 hover:bg-primary-100 transition-colors">
            <div className="text-2xl font-bold text-primary-600">0</div>
            <div className="text-secondary-600 mt-1">Tools Enabled</div>
          </div>
          
          {/* Cost Card */}
          <div className="rounded-lg border p-4 hover:bg-primary-100 transition-colors">
            <div className="text-2xl font-bold text-primary-600">$0.00</div>
            <div className="text-secondary-600 mt-1">Today's Cost</div>
          </div>
        </div>
      )}

      {/* Recent Chats */}
      {recentChats.length > 0 ? (
        <div>
          <h3 className="text-sm font-medium text-secondary-600 mb-4">Recent Chats</h3>
          <div className="space-y-3 max-h-40 overflow-y-auto">
            {recentChats.map((chat) => (
              <div
                key={chat.session_id}
                className="p-3 rounded border hover:bg-primary-100 transition-colors cursor-pointer"
                onClick={() => {
                  // Navigate to chat or reload with this session
                  window.location.href = `/chat?session=${chat.session_id}`
                }}
              >
                <div className="font-medium">{chat.title || `Session ${chat.session_id.slice(0, 8)}`}</div>
                <div className="text-xs text-secondary-500">
                  {chat.last_message || "No messages yet"} • 
                  {new Date(chat.last_activity).toLocaleTimeString()}
                </div>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <p className="text-secondary-500">No recent chats found</p>
      )}
    </div>
  )
}