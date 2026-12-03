import React, { useState, useEffect, useRef, useCallback } from "react"
import { useNavigate, useParams } from "react-router-dom"
import axios from "axios"
import { useWebSocket } from "../hooks/useWebSocket"
import { useChat } from "../hooks/useChat"
import { useModel } from "../hooks/useModel"
import { useToolsets } from "../hooks/useToolsets"
import { useProfile } from "../hooks/useProfile"
import { v4 as uuidv4 } from "uuid"

import { MessageBubble } from "../components/MessageBubble"
import { InputBar } from "../components/InputBar"
import { TypingIndicator } from "../components/TypingIndicator"
import { Sidebar } from "../components/Sidebar"

// CSS imports
import "./styles.css"

interface Message {
  id: string
  role: "user" | "assistant" | "tool"
  content: string
  timestamp: number
  toolCallId?: string
  name?: string
}

export default function ChatPage() {
  const navigate = useNavigate()
  const [sessionIdLocal, setSessionIdLocal] = useState<string | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [model, setModel] = useState<string>("anthropic/claude-sonnet-4")
  const [toolsets, setToolsets] = useState<string[]>(["jarvis-cli"])
  const [profile, setProfile] = useState<string>("default")
  const textRef = useRef<HTMLTextAreaElement>(null)

  // WebSocket hook for real-time updates
  const { connectionStatus, sendMessage: wsSendMessage } = useWebSocket(
    sessionIdLocal || "default"
  )

  // Chat hook for state management
  const {
    chatState,
    sendMessage,
    handleInputChange,
    handleSubmit,
    clearInput,
    isTyping,
    messages: wsMessages,
  } = useChat(
    sessionIdLocal || "default",
    model,
    toolsets,
    profile
  )

  // Model hook
  const {
    availableModels,
    selectModel,
    isModelLoading,
  } = useModel()

  // Toolsets hook
  const {
    availableToolsets,
    toggleToolset,
    isToolsetLoading,
  } = useToolsets()

  // Profile hook
  const {
    availableProfiles,
    switchProfile,
    isProfileLoading,
  } = useProfile()

  // Effect: sync WebSocket messages with local state
  useEffect(() => {
    if (wsMessages && wsMessages.length > 0) {
      setMessages(prev => [...prev, ...wsMessages])
    }
  }, [wsMessages])

  // Effect: sync chat state with local messages
  useEffect(() => {
    if (chatState.messages && chatState.messages.length > 0) {
      setMessages(chatState.messages)
    }
  }, [chatState.messages])

  // Effect: update session ID from props/URL
  useEffect(() => {
    // If we have a session ID from the URL or auth, use it
    if (sessionIdLocal) {
      setSessionIdLocal(sessionIdLocal)
    }
  }, [sessionIdLocal])

  // Handle WebSocket messages
  useEffect(() => {
    return wsSendMessage ? () => {} : null
  }, [wsSendMessage])

  // Global keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Cmd+K or Ctrl+K: focus the input
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault()
        setInput("")
        textRef.current?.focus()
      }
      
      // Escape: hide action menus
      if (e.key === "Escape") {
        setShowActionMenu(false)
        setActionMenuTarget(null)
      }
    }
    
    document.addEventListener("keydown", handleKeyDown)
    return () => document.removeEventListener("keydown", handleKeyDown)
  }, [setShowActionMenu, setActionMenuTarget, textRef])

  // Handle form submission
  const handleSend = useCallback(async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim()) return
    
    const message = input.trim()
    setIsLoading(true)
    
    try {
      // Send via WebSocket first
      await wsSendMessage?.({
        type: "message",
        message,
      })
      
      // Also send via API as fallback
      const response = await axios.post(
        `/api/chat`,
        { message, session_id: sessionIdLocal },
        { withCredentials: true }
      )
      
      // Update local state with response
      setMessages(prev => [...prev, {
        id: uuidv4(),
        role: "user",
        content: message,
        timestamp: Date.now(),
      }])
      
      setMessages(prev => [...prev, {
        id: uuidv4(),
        role: "assistant",
        content: response.data.response || "",
        timestamp: Date.now(),
      }])
      
    } catch (err) {
      console.error("Send error:", err)
    } finally {
      setInput("")
      setIsLoading(false)
      clearInput()
    }
  }, [input, wsSendMessage, sessionIdLocal, model, toolsets, profile])

  return (
    <div className="flex flex-flex-col h-screen">
      {/* Header */}
      <header className="border-b border-secondary-200 p-4 flex items-center justify-between">
        <h1 className="text-xl font-bold text-primary-600">
          Hermes Chat
        </h1>
        
        <div className="flex items-center gap-2">
          <span className="text-sm text-secondary-500">
            Session: {sessionIdLocal || "new"}
          </span>
          
          <select
            value={model}
            onChange={(e) => setModel(e.target.value)}
            className="rounded border p-1 text-sm"
          >
            {availableModels.map((m) => (
              <option key={m.id} value={m.id}>
                {m.id.split("/")[1] || m.id}
              </option>
            ))}
          </select>
        </div>
      </header>

      {/* Sidebar */}
      <Sidebar
        profile={profile}
        onProfileChange={setProfile}
        toolsets={toolsets}
        onToolsetToggle={toggleToolset}
        profiles={availableProfiles}
        onProfileSwitch={switchProfile}
      />

      {/* Main chat area */}
      <div className="flex-1 flex flex-col overflow-y-auto p-4">
        {/* Status bar */}
        {isTyping && <TypingIndicator />}

        {/* Messages area */}
        <div className="flex-1 space-y-4" ref={messageEndRef}>
          {messages.map((msg) => (
            <MessageBubble
              key={msg.id}
              msg={msg}
              profile={profile}
              onAction={({ label }) => {
                // Handle message actions
                console.log("Message action:", label)
                // Could: copy, regenerate, delete
                if (label === "Copy") {
                  // Will be copied via the MessageBubble's internal handler
                }
              }}
            />
          ))}
          
          {/* Auto-scroll ref - placed after messages */}
          <div
            ref={messageEndRef}
            className="hidden"
          />
        </div>
      </div>

      {/* Input bar */}
      <InputBar
        input={input}
        onChange={handleInputChange}
        onSubmit={handleSend}
        isLoading={isLoading || isModelLoading || isToolsetLoading || isProfileLoading}
        placeholder="Type a message..."
      />
    </div>
  )
}

/* ========== Component Ref ========== */
const messageEndRef = React.createRef<HTMLDivElement>()