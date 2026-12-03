import * as React from "react";
import type { Session, Message } from "./types";
import { useChatStore } from "../lib/chatStore";

interface MessageListProps {
  sessionId: string;
  onRename?: (id: string, title: string) => void;
  onDelete?: (id: string) => void;
}

export default function MessageList({ sessionId, onRename, onDelete }: MessageListProps) {
  const { getSessionMessages: getMessages, getSession } = useChatStore();
  const messages = getMessages(sessionId);
  const session = getSession(sessionId);

  const formattedTime = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  };

  const handleRename = () => {
    const input = document.getElementById("session-title-input") as HTMLInputElement;
    if (!input) return;
    const newTitle = input.value.trim() || session?.title || "New chat";
    if (onRename) {
      onRename(sessionId, newTitle);
    }
  };

  return (
    <div className="message-list">
      {messages.map((message) => (
        <div
          key={message.id}
          className={`message-bubble message-${message.role}`}
        >
          {message.role === "user" && (
            <div className="message-header">
              <span className="message-role">You</span>
              <span className="message-time">{formattedTime(message.timestamp)}</span>
            </div>
          )}
          {message.role === "assistant" && (
            <div className="message-header">
              <span className="message-role agent">Jarvis</span>
              <span className="message-time">{formattedTime(message.timestamp)}</span>
            </div>
          )}
          {message.role === "error" && (
            <div className="message-header">
              <span className="message-role error">Error</span>
              <span className="message-time">{formattedTime(message.timestamp)}</span>
            </div>
          )}
          <div
            className="message-content"
            dangerouslySetInnerHTML={{ __html: message.content }}
          />
        </div>
      ))}
    </div>
  );
}
