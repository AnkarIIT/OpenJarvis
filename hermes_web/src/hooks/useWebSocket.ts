import { useEffect, useState, useRef } from "react"

export function useWebSocket(sessionId: string) {
  const [connectionStatus, setConnectionStatus] = useState<"disconnected" | "connecting" | "connected">("disconnected")
  const [messages, setMessages] = useState<any[]>([])
  const wsRef = useRef<WebSocket | null>(null)
  const lastMessageIdRef = useRef<string>("")

  // Connect/disconnect management
  useEffect(() => {
    if (!sessionId) {
      setConnectionStatus("disconnected")
      return
    }

    setConnectionStatus("connecting")
    
    const ws = new WebSocket(`ws://localhost:8000/ws/${sessionId}`)
    wsRef.current = ws

    ws.onopen = () => {
      setConnectionStatus("connected")
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        setMessages(prev => {
          // Avoid duplicates
          if (prev.some(m => m.id === data.id)) return prev
          return [...prev, data]
        })
        
        // Auto-scroll: keep last message in view
        lastMessageIdRef.current = data.id
      } catch (e) {
        console.error("WebSocket message parse error:", e)
      }
    }

    ws.onclose = () => {
      setConnectionStatus("disconnected")
      // Attempt reconnection after a delay
      setTimeout(() => {
        if (wsRef.current?.readyState !== WebSocket.OPEN) {
          wsReconnect()
        }
      }, 3000)
    }

    ws.onerror = (error) => {
      console.error("WebSocket error:", error)
      setConnectionStatus("disconnected")
    }

    // Cleanup on unmount
    return () => {
      if (wsRef.current) {
        wsRef.current.close()
      }
    }
  }, [sessionId])

  const wsReconnect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close()
    }
    wsRef.current = new WebSocket(`ws://localhost:8000/ws/${sessionId}`)
  }, [sessionId])

  // Send message via WebSocket
  const sendMessage = useCallback((data: any) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(data))
    }
  }, [])

  return {
    connectionStatus,
    messages,
    sendMessage,
  }
}