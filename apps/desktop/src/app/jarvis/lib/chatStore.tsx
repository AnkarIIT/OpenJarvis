import { createContext, useContext, useState, useEffect, useCallback } from "react";
import type { Session, Message } from "../chat/types";

interface ChatStoreSettings {
  name: string;
  theme: string;
  petEnabled: boolean;
  petWakeWord: string;
  petResponseStyle: string;
  petVoice: string;
  openaiKey: string;
  anthropicKey: string;
  geminiKey: string;
  aiProvider: string;
}

interface ChatStore {
  sessions: Session[];
  activeSessionId: string | null;
  setActiveSessionId: (id: string) => void;
  settings: ChatStoreSettings;
  addSession: (session: Session) => void;
  updateSession: (id: string, updates: Partial<Session>) => void;
  deleteSession: (id: string) => void;
  renameSession: (id: string, title: string) => void;
  addMessage: (sessionId: string, message: Message) => void;
  updateMessage: (sessionId: string, messageId: string, content: string, role?: Message["role"]) => void;
  getSession: (id: string) => Session | undefined;
  getSessionMessages: (sessionId: string) => Message[];
}

// Simple in-memory chat store (can be replaced with SQLite later)
const getStorage = () => {
  if (typeof window !== "undefined") {
    return localStorage;
  }
  return null;
};

const storage = getStorage();

interface ChatStoreContextType extends ChatStore {
  saveSettings: (settings: Partial<ChatStoreSettings>) => void;
  getAgentName: () => string;
}

const defaultSettings = {
  name: "JONSKY",
  theme: "system",
  petEnabled: false,
  petWakeWord: "Hey Jarvis",
  petResponseStyle: "friendly",
  petVoice: "en-US-SteffanDivineNeural",
  openaiKey: "",
  anthropicKey: "",
  geminiKey: "",
  aiProvider: "local",
};

const ChatStoreContext = createContext<ChatStoreContextType | null>(null);

export function ChatStoreProvider({ children }: { children: React.ReactNode }) {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [activeSessionId, setActiveSessionIdState] = useState<string | null>(null);
  const [settings, setSettings] = useState<ChatStoreContextType["settings"]>(defaultSettings);

  // Load from localStorage
  useEffect(() => {
    if (storage) {
      const stored = storage.getItem("jarvis_sessions");
      if (stored) {
        try {
          setSessions(JSON.parse(stored));
        } catch {
          /* ignore */
        }
      }
      const storedSettings = storage.getItem("jarvis_settings");
      if (storedSettings) {
        try {
          setSettings({ ...defaultSettings, ...JSON.parse(storedSettings) });
        } catch {
          /* ignore */
        }
      }
    }
  }, []);

  // Save to localStorage when sessions or settings change
  useEffect(() => {
    if (storage) {
      storage.setItem("jarvis_sessions", JSON.stringify(sessions));
    }
  }, [sessions]);

  useEffect(() => {
    if (storage) {
      storage.setItem("jarvis_settings", JSON.stringify(settings));
    }
  }, [settings]);

  const addSession = useCallback((session: Session) => {
    setSessions(prev => [session, ...prev]);
  }, []);

  const updateSession = useCallback((id: string, updates: Partial<Session>) => {
    setSessions(prev => prev.map(s => s.id === id ? { ...s, ...updates, updatedAt: new Date().toISOString() } : s));
  }, []);

  const deleteSession = useCallback((id: string) => {
    setSessions(prev => prev.filter(s => s.id !== id));
  }, []);

  const renameSession = useCallback((id: string, title: string) => {
    updateSession(id, { title });
  }, [updateSession]);

  const addMessage = useCallback((sessionId: string, message: Message) => {
    setSessions(prev => prev.map(s => {
      if (s.id !== sessionId) return s;
      return {
        ...s,
        messages: [...s.messages, message],
        updatedAt: new Date().toISOString(),
      };
    }));
  }, []);

  const updateMessage = useCallback((sessionId: string, messageId: string, content: string, role?: Message["role"]) => {
    setSessions(prev => prev.map(s => {
      if (s.id !== sessionId) return s;
      return {
        ...s,
        messages: s.messages.map(m => {
          if (m.id !== messageId) return m;
          return { ...m, content, role: role ?? m.role };
        }),
        updatedAt: new Date().toISOString(),
      };
    }));
  }, []);

  const getSession = useCallback((id: string) => {
    return sessions.find(s => s.id === id);
  }, [sessions]);

  const getSessionMessages = useCallback((sessionId: string) => {
    const session = getSession(sessionId);
    return session?.messages || [];
  }, [getSession]);

  const saveSettings = useCallback((newSettings: Partial<ChatStoreContextType["settings"]>) => {
    setSettings(prev => {
      const next = { ...prev, ...newSettings };
      // Also save to localStorage
      if (storage) {
        storage.setItem("jarvis_settings", JSON.stringify(next));
      }
      return next;
    });
  }, []);

  const getAgentName = useCallback(() => {
    return settings.name || "Jarvis";
  }, [settings.name]);

  const value: ChatStoreContextType = {
    sessions,
    activeSessionId,
    setActiveSessionId: setActiveSessionIdState,
    addSession,
    updateSession,
    deleteSession,
    renameSession,
    addMessage,
    updateMessage,
    getSession,
    getSessionMessages,
    settings,
    saveSettings,
    getAgentName,
  };

  return (
    <ChatStoreContext.Provider value={value}>
      {children}
    </ChatStoreContext.Provider>
  );
}

export function useChatStore(): ChatStoreContextType {
  const context = useContext(ChatStoreContext);
  if (!context) {
    throw new Error("useChatStore must be used within a ChatStoreProvider");
  }
  return context;
}
