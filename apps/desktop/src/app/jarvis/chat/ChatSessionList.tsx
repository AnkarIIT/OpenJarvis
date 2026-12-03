import * as React from "react";
import { useChatStore } from "../lib/chatStore";

interface ChatSessionListProps {
  search: string;
  onSelect: (id: string) => void;
  onDelete: (id: string) => void;
}

export default function ChatSessionList({ search, onSelect, onDelete }: ChatSessionListProps) {
  const { sessions, activeSessionId, renameSession } = useChatStore();
  const filteredSessions = sessions
    .filter(s => s.title.toLowerCase().includes(search.toLowerCase()))
    .slice(0, 20);

  const handleRename = (sessionId: string) => {
    const input = document.getElementById(`session-title-${sessionId}`) as HTMLInputElement;
    if (!input) return;
    const newTitle = input.value.trim() || sessionId;
    renameSession(sessionId, newTitle);
  };

  return (
    <div className="session-list">
      {filteredSessions.map(session => (
        <div
          key={session.id}
          className={`session-row ${activeSessionId === session.id ? "active" : ""}`}
          onClick={() => onSelect(session.id)}
        >
          {session.title.startsWith("New chat") ? (
            <div className="session-new-indicator">+</div>
          ) : (
            <span className="session-dots">
              <span /><span /><span />
            </span>
          )}
          <div className="session-content">
            <div className="session-name-row">
              <span className="session-name">{session.title}</span>
              <span className="session-date">
                {new Date(session.updatedAt).toLocaleDateString()}
              </span>
            </div>
          </div>
          <div className="session-actions">
            <button
              className="session-action-btn"
              onClick={(e) => {
                e.stopPropagation();
                handleRename(session.id);
              }}
              title="Rename"
            >
              ✎
            </button>
            <button
              className="session-action-btn delete"
              onClick={(e) => {
                e.stopPropagation();
                onDelete(session.id);
              }}
              title="Delete"
            >
              ✕
            </button>
          </div>
        </div>
      ))}
      {filteredSessions.length === 0 && (
        <div className="empty-sessions">
          <p>No sessions yet. Start a conversation above.</p>
        </div>
      )}
    </div>
  );
}
