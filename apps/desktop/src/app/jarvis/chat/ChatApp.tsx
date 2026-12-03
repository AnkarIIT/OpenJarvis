import React, { useState, useEffect, useCallback, useMemo, useRef } from "react";
import { useNavigate, useLocation } from "react-router";
import type { Session, Message, ChatSession } from "./types";
import ChatComposer from "./ChatComposer";
import MessageList from "./MessageList";
import ChatSessionList from "./ChatSessionList";
import SettingsPage from "../settings/SettingsPage";
import TermsPage from "../pages/TermsPage";
import PrivacyPage from "../pages/PrivacyPage";
import AboutPage from "../pages/AboutPage";
import { useChatStore } from "../lib/chatStore";
import { useAgent } from "../lib/useAgent";
import "./styles.css";

const SURFACES = [
  { id: "home", label: "Chat" },
  { id: "settings", label: "Settings" },
  { id: "terms", label: "Terms" },
  { id: "privacy", label: "Privacy" },
  { id: "about", label: "About" },
];

export default function ChatApp() {
  const navigate = useNavigate();
  const location = useLocation();
  const { sessions, addSession, updateSession, deleteSession, activeSessionId, setActiveSessionId, addMessage, updateMessage, getSession, getSessionMessages } = useChatStore();
  const { agent, isAgentReady, sendMessage, error: agentError } = useAgent();
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [activeSurface, setActiveSurface] = useState("home");
  const [sessionSearch, setSessionSearch] = useState("");

  useEffect(() => {
    const path = location.pathname;
    const id = path.split("/settings/")[1]?.split("/")[0];
    if (path.startsWith("/settings")) {
      if (id === "terms") setActiveSurface("terms");
      else if (id === "privacy") setActiveSurface("privacy");
      else if (id === "about") setActiveSurface("about");
      else setActiveSurface("settings");
    } else {
      setActiveSurface("home");
    }
  }, [location.pathname]);

  useEffect(() => {
    if (sessions.length === 0) {
      const now = new Date().toISOString();
      const session: Session = {
        id: crypto.randomUUID(),
        title: "New chat",
        createdAt: now,
        updatedAt: now,
        messages: [],
        isShared: false,
        isArchived: false,
      };
      addSession(session);
      setActiveSessionId(session.id);
    }
  }, []);

  const filteredSessions = useMemo(() => {
    if (!sessionSearch) return sessions.slice(0, 20);
    const q = sessionSearch.toLowerCase();
    return sessions
      .filter(s => s.title.toLowerCase().includes(q) || s.id.includes(q))
      .slice(0, 20);
  }, [sessions, sessionSearch]);

  const handleNewChat = () => {
    const now = new Date().toISOString();
    const session: Session = {
      id: crypto.randomUUID(),
      title: "New chat",
      createdAt: now,
      updatedAt: now,
      messages: [],
      isShared: false,
      isArchived: false,
    };
    addSession(session);
    setActiveSessionId(session.id);
    setSidebarOpen(true);
  };

  const handleSelectSession = (id: string) => {
    setActiveSessionId(id);
    setSidebarOpen(true);
  };

  const handleDeleteSession = (id: string) => {
    deleteSession(id);
    if (activeSessionId === id) {
      const remaining = sessions.filter(s => s.id !== id);
      if (remaining.length > 0) {
        setActiveSessionId(remaining[0].id);
      } else {
        const now = new Date().toISOString();
        const session: Session = {
          id: crypto.randomUUID(),
          title: "New chat",
          createdAt: now,
          updatedAt: now,
          messages: [],
          isShared: false,
          isArchived: false,
        };
        addSession(session);
        setActiveSessionId(session.id);
      }
    }
  };

  const handleRenameSession = (id: string, newTitle: string) => {
    updateSession(id, { title: newTitle });
  };

  const handleSendMessage = useCallback(async (text: string, messageId: string, media: string[] = []) => {
    if (!agent || !activeSessionId) return;
    const session = getSession(activeSessionId);
    if (!session) return;

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: text,
      media: media.length > 0 ? media : undefined,
      timestamp: new Date().toISOString(),
    };
    addMessage(activeSessionId, userMessage);
    updateSession(activeSessionId, { messages: [...session.messages, userMessage] });

    try {
      const response = await sendMessage(text, activeSessionId);
      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response,
        timestamp: new Date().toISOString(),
      };
      addMessage(activeSessionId, assistantMessage);
      updateSession(activeSessionId, { messages: [...session.messages, assistantMessage] });
    } catch (err: any) {
      const errorMsg: Message = {
        id: crypto.randomUUID(),
        role: "error",
        content: `Error: ${err.message}`,
        timestamp: new Date().toISOString(),
      };
      addMessage(activeSessionId, errorMsg);
      updateSession(activeSessionId, { messages: [...session.messages, errorMsg] });
    }
  }, [agent, activeSessionId]);

  const handleKeyPress = useCallback((e: KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      const composer = document.getElementById("chat-composer") as HTMLElement;
      if (composer) {
        const input = composer.querySelector("input, textarea") as HTMLInputElement;
        if (input) {
          const text = input.value;
          if (text.trim()) {
            handleSendMessage(text.trim(), crypto.randomUUID());
            input.value = "";
          }
        }
      }
    }
  }, [handleSendMessage]);

  useEffect(() => {
    window.addEventListener("keydown", handleKeyPress);
    return () => window.removeEventListener("keydown", handleKeyPress);
  }, [handleKeyPress]);

  const surface = SURFACES.find(s => s.id === activeSurface) || SURFACES[0];

  return (
    <div className="jarvis-app" data-theme="system">
      <div className={`sidebar ${sidebarOpen ? "open" : "closed"}`}>
        <div className="sidebar-header">
          <h2>{surface.label}</h2>
          <button className="sidebar-new-chat" onClick={handleNewChat} title="New chat (Ctrl+N)">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 5v14M12 5l4-4M12 5l4 4"/>
            </svg>
          </button>
        </div>

        <div className="sidebar-search">
          <input
            type="text"
            placeholder="Search sessions..."
            value={sessionSearch}
            onChange={(e) => setSessionSearch(e.target.value)}
          />
        </div>

        <div className="sidebar-sessions">
          {filteredSessions.map(session => (
            <div
              key={session.id}
              className={`session-item ${activeSessionId === session.id ? "active" : ""}`}
              onClick={() => handleSelectSession(session.id)}
            >
              <span className="session-title">{session.title}</span>
              <span className="session-date">
                {new Date(session.updatedAt).toLocaleDateString()}
              </span>
            </div>
          ))}
          {filteredSessions.length === 0 && (
            <div className="empty-sessions">
              <p>No sessions yet. Start a conversation above.</p>
            </div>
          )}
        </div>

        <div className="sidebar-footer">
          <button className="sidebar-nav-item" onClick={() => navigate("/settings")}>
            Settings
          </button>
          <button className="sidebar-nav-item" onClick={() => navigate("/terms")}>
            Terms
          </button>
          <button className="sidebar-nav-item" onClick={() => navigate("/privacy")}>
            Privacy
          </button>
          <button className="sidebar-nav-item" onClick={() => navigate("/about")}>
            About
          </button>
        </div>
      </div>

      <div className="main-content">
        <div className="content-scroll">
          {surface.id === "home" && activeSessionId && (
            <>
              <MessageList sessionId={activeSessionId} onRename={handleRenameSession} onDelete={handleDeleteSession} />
              <ChatComposer onSend={handleSendMessage} />
            </>
          )}
          {surface.id === "settings" && <SettingsPage />}
          {surface.id === "terms" && <TermsPage />}
          {surface.id === "privacy" && <PrivacyPage />}
          {surface.id === "about" && <AboutPage />}
        </div>
      </div>

      <button className="mobile-sidebar-toggle" onClick={() => setSidebarOpen(!sidebarOpen)}>
        {sidebarOpen ? "View Sessions" : "Close"}
      </button>
    </div>
  );
}
