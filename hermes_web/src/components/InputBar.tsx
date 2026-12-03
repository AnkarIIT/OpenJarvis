import React, { useRef, useState } from "react"

interface InputBarProps {
  input: string
  onChange: (e: React.ChangeEvent) => void
  onSubmit: (e: React.FormEvent) => void
  isLoading: boolean
  placeholder: string
}

// Keyboard shortcut types
type KeyboardShortcut =
  | "send-on-enter"      // Enter sends, Shift+Enter newline
  | "send-on-cmd-enter"  // Cmd+Enter sends, Shift+Enter newline  
  | "send-on-meta-enter" // Meta (Cmd/Ctrl)+Enter sends

export function InputBar({ input, onChange, onSubmit, isLoading, placeholder }: InputBarProps) {
  const textRef = useRef<HTMLTextAreaElement>(null)

  const handleKeyDown = (e: React.KeyboardEvent) => {
    // Shift+Enter: insert newline (default browser behavior)
    if (e.key === "Enter" && e.shiftKey) {
      // Allow default newline insertion
      return
    }
    
    // Cmd+Enter or Ctrl+Enter: send message
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
      e.preventDefault()
      onSubmit(e)
      return
    }
  }

  return (
    <form
      onSubmit={onSubmit}
      className="flex gap-2 p-3 border-t border-secondary-200 bg-white rounded-b-lg shadow-sm"
    >
      <textarea
        ref={textRef}
        value={input}
        onChange={onChange}
        onKeyDown={handleKeyDown}
        placeholder={placeholder}
        disabled={isLoading}
        rows={1}
        maxRows={4}
        className={`
          flex-1 rounded-lg border border-secondary-300 px-3 py-2 text-sm 
          focus:outline-none focus:ring-2 focus:ring-primary-500 
          focus:border-primary-500 transition-colors
          ${isLoading ? "opacity-50 cursor-not-allowed" : ""}
        `}
        aria-disabled={isLoading}
        aria-busy={isLoading}
      />
      
      <button
        type="submit"
        disabled={isLoading || !input.trim()}
        className={`
          px-4 py-2 rounded-lg bg-primary-600 text-white text-sm 
          font-medium hover:bg-primary-700 transition-colors 
          ${isLoading ? "opacity-50 cursor-not-allowed" : ""}
        `}
        aria-disabled={isLoading}
        aria-busy={isLoading}
        title="Send message">
        Send
      </button>
    </form>
  )
}