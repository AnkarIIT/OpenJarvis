import { useState, useEffect, useRef, useCallback } from "react"
import axios from "axios"

interface ChatState {
  messages: Message[]
  isLoading: boolean
}

export interface Message {
  id: string
  role: "user" | "assistant" | "tool"
  content: string
  timestamp: number
  toolCallId?: string
  name?: string
}

export function useChat(
  sessionId: string,
  model: string,
  toolsets: string[],
  profile: string
) {
  const [messages, setMessages] = useState<Message[]>([])
  const [isLoading, setIsLoading] = useState(false)

  // Send message via API
  const sendMessage = useCallback(async (msg: string) => {
    setIsLoading(true)
    try {
      const response = await axios.post(
        "/api/chat",
        { message: msg, session_id: sessionId, model, toolsets, profile },
        { withCredentials: true }
      )
      
      const assistantResponse = response.data.response || "No response"
      
      setMessages(prev => [...prev, 
        { id: uuidv4(), role: "user", content: msg, timestamp: Date.now() },
        { id: uuidv4(), role: "assistant", content: assistantResponse, timestamp: Date.now() }
      ])
      
      return response.data
    } catch (error) {
      console.error("Chat send error:", error)
      setMessages(prev => [...prev, {
        id: uuidv4(),
        role: "user",
        content: msg,
        timestamp: Date.now()
      }, {
        id: uuidv4(),
        role: "assistant",
        content: "❌ Error: " + (error.response?.data?.detail || error.message),
        timestamp: Date.now()
      }])
    } finally {
      setIsLoading(false)
    }
  }, [sessionId, model, toolsets, profile])

  // Handle input change
  const handleInputChange = useCallback((e: React.ChangeEvent<HTMLTextAreaElement | HTMLInputElement>) => {
    // Could add debouncing or preview here
  }, [])

  // Clear input
  const clearInput = useCallback(() => {
    // State managed by parent component
  }, [])

  return {
    chatState: { messages, isLoading },
    sendMessage,
    handleInputChange,
    clearInput,
  }
}

// Helper - need uuid import
const uuidv4 = () => Math.random().toString(36).substr(2, 9)