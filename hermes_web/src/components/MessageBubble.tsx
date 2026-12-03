import React, { useState, useRef, useCallback } from "react"

interface MessageAction {
  label: string
  onClick: (msg: Message) => void
  disabled?: boolean
}

interface MessageBubbleProps {
  msg: {
    id: string
    role: "user" | "assistant" | "tool"
    content: string
    timestamp: number
    toolCallId?: string
    name?: string
  }
  profile: string
  onAction?: (action: MessageAction) => void
}

export function MessageBubble({ msg, profile, onAction }: MessageBubbleProps) {
  const isUser = msg.role === "user"
  const isAssistant = msg.role === "assistant"
  const isTool = msg.role === "tool"
  
  const sideClass = isUser ? "justify-end" : "justify-start"
  const bgClass = isUser => {
    // Use primary for user messages
    return isUser ? "bg-primary-100 text-primary-900" : "bg-secondary-100 text-secondary-900"
  }()

  // Format timestamp
  const timeAgo = new Date(msg.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })

  // Handle tool calls
  if (isTool && msg.name) {
    return (
      <div
        key={msg.id}
        className={`
          rounded-lg max-w-[80%] mx-2 px-3 py-2 ${sideClass} ${bgClass}
          text-sm
          my-1
        `}
      >
        <div className="font-medium text-primary-800">{msg.name}</div>
        <div className="mt-1">{msg.content}</div>
        <div className="text-xs text-primary-500 mt-1">{timeAgo}</div>
      </div>
    )
  }

  // Context menu state for message actions
  const [showActionMenu, setShowActionMenu] = useState(false)
  const [actionMenuTarget, setActionMenuTarget] = useState<Message | null>(null)
  const actionMenuRef = useRef<HTMLDivElement>(null)

  // Show context menu at mouse position
  const handleContextMenu = useCallback((e: React.MouseEvent) => {
    e.preventDefault()
    setShowActionMenu(true)
    setActionMenuTarget(msg)
  }, [msg])

  // Hide context menu
  const hideActionMenu = useCallback(() => {
    setShowActionMenu(false)
    setActionMenuTarget(null)
  }, [])

  // Handle action selection
  const handleAction = useCallback((action: MessageAction) => {
    hideActionMenu()
    onAction?.(action)
  }, [onAction])

  // Regular user/assistant messages with context menu
  const messageRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    // Hide menu when clicking elsewhere
    const handleClickOutside = (e: MouseEvent) => {
      if (messageRef.current && !messageRef.current.contains(e.target as Node)) {
        hideActionMenu()
      }
    }
    document.addEventListener("click", handleClickOutside)
    return () => document.removeEventListener("click", handleClickOutside)
  }, [hideActionMenu])

  // Regular user/assistant messages
  return (
    <div
      ref={messageRef}
      key={msg.id}
      className={`
        rounded-lg max-w-[80%] mx-2 px-3 py-2 ${sideClass} ${bgClass}
        text-sm
        my-1
        break-normal
        relative
      `}
      onContextMenu={handleContextMenu}
    >
      <p dangerouslySetInnerHTML={{ __html: msg.content }} />
      <div className="text-xs text-secondary-500 mt-1">{timeAgo}</div>

      {/* Action menu */}
      {showActionMenu && actionMenuTarget === msg && (
        <div
          ref={actionMenuRef}
          className={
            "absolute right-0 mt-2 w-48 rounded-lg bg-white shadow-lg p-1 z-10 border border-secondary-200 min-w"
          }
        >
          <div
            onClick={() =>
              handleAction({
                label: "Copy",
                onClick: (m: Message) => {
                  // Copy to clipboard
                  navigator.clipboard.writeText(m.content)
                },
                disabled: !msg.content,
              })
            }
            className="px-3 py-2 text-sm hover:bg-secondary-100 cursor-pointer"
          >
            Copy
          </div>
          <div
            onClick={() =>
              handleAction({
                label: "Regenerate",
                onClick: (m: Message) => {
                  // Would trigger message regeneration
                  console.log("Regenerate:", m.content)
                },
                disabled: msg.role !== "assistant",
              })
            }
            className="px-3 py-2 text-sm hover:bg-secondary-100 cursor-pointer"
          >
            Regenerate
          </div>
          {msg.role === "assistant" && (
            <div
              onClick={() =>
                handleAction({
                  label: "Delete",
                  onClick: (m: Message) => {
                    // Would delete the message
                    console.log("Delete:", m.id)
                  },
                })
              }
              className="px-3 py-2 text-sm hover:bg-secondary-100 cursor-pointer text-red-600"
            >
              Delete
            </div>
          )}
        </div>
      )}
    </div>
  )
}