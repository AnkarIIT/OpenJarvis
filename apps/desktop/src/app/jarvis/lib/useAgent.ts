import { useState, useCallback, useRef, useEffect } from "react";
import { useChatStore } from "./chatStore";

// Type definitions
interface AgentMessage {
  id: string;
  role: "user" | "assistant" | "error";
  content: string;
  timestamp: string;
}

interface AgentClient {
  baseUrl: string;
  model: string;
  agentName: string;
  isReady: boolean;
  connect: () => Promise<void>;
  disconnect: () => void;
  sendMessage: (text: string, sessionId: string) => Promise<string>;
  streamMessage: (text: string, sessionId: string) => Promise<string>;
  isConnected: boolean;
  error: Error | null;
}

interface WebSocketMessage {
  id?: string;
  method?: string;
  params?: Record<string, unknown>;
  result?: unknown;
  error?: { message: string };
  jsonrpc?: string;
}

// Check if the backend is reachable
const checkBackendConnection = async (baseUrl: string): Promise<boolean> => {
  try {
    const response = await fetch(`${baseUrl}/api/status`, { method: "GET" });
    return response.ok;
  } catch {
    return false;
  }
};

export function useAgent(options: { model?: string; baseUrl?: string } = {}) {
  const { settings } = useChatStore();
  const [agent, setAgent] = useState<AgentClient | null>(null);
  const [isAgentReady, setIsAgentReady] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const messageIdRef = useRef(0);

  // Initialize the agent with the user's model preference
  // In a real implementation, this would connect to the Hermes backend
  // For now, we provide a mock agent that returns placeholder responses

  const initializeAgent = useCallback(() => {
    const baseUrl = options.baseUrl || "http://localhost:8765";
    const model = options.model || "gpt-4o-mini";

    // Check if backend is reachable
    checkBackendConnection(baseUrl).then(reachable => {
      if (!reachable) {
        // Fallback to mock agent for local testing
        const mockAgent: AgentClient = {
          baseUrl,
          model,
          agentName: settings.name || "Jarvis",
          isReady: true,
          connect: () => Promise.resolve(),
          disconnect: () => {},
          sendMessage: async (text: string, sessionId: string) => {
            return mockAgentResponse(text, settings.petResponseStyle || "friendly");
          },
          streamMessage: async (text: string, sessionId: string) => {
            const response = await mockAgentResponse(text, settings.petResponseStyle || "friendly");
            return response;
          },
          isConnected: false,
          error: null,
        };
        setAgent(mockAgent);
        setIsAgentReady(true);
        setError(null);
        return;
      }

      // Connect to the local Jarvis AI Backend
      const agentClient: AgentClient = {
        baseUrl,
        model,
        agentName: settings.name || "Jarvis",
        isReady: true,
        connect: async () => {
          console.log("Connected to local Jarvis AI Backend");
        },
        disconnect: () => {
          console.log("Disconnected from local Jarvis AI Backend");
        },
        sendMessage: async (text: string, sessionId: string) => {
          const response = await fetch(`${baseUrl}/api/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              message: text,
              session_id: sessionId,
              model,
              agent_name: settings.name || "Jarvis",
              provider: settings.aiProvider || "local",
              openai_key: settings.openaiKey || "",
              anthropic_key: settings.anthropicKey || "",
              gemini_key: settings.geminiKey || "",
            }),
          });

          if (!response.ok) {
            throw new Error(`Backend error: ${response.status}`);
          }

          const data = await response.json();
          return data.response;
        },
        streamMessage: async (text: string, sessionId: string) => {
          const response = await fetch(`${baseUrl}/api/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              message: text,
              session_id: sessionId,
              model,
              agent_name: settings.name || "Jarvis",
              provider: settings.aiProvider || "local",
              openai_key: settings.openaiKey || "",
              anthropic_key: settings.anthropicKey || "",
              gemini_key: settings.geminiKey || "",
            }),
          });

          if (!response.ok) {
            throw new Error(`Backend error: ${response.status}`);
          }

          const data = await response.json();
          return data.response;
        },
        isConnected: true,
        error: null,
      };

      setAgent(agentClient);
      setIsAgentReady(true);
      setError(null);
    });
  }, [options.model, options.baseUrl, settings.name, settings.petResponseStyle]);

  useEffect(() => {
    initializeAgent();
  }, [initializeAgent]);

  // Initialize on mount
  // NOTE: do NOT call initializeAgent() here — it is a side effect that runs on
  // render (twice in StrictMode) and would double-initialize the agent. The
  // useEffect below is the single source of truth.

  const sendMessage = useCallback(async (text: string, sessionId: string): Promise<string> => {
    if (!agent || !isAgentReady) {
      throw new Error("Agent is not ready. Please check your configuration.");
    }
    return agent.sendMessage(text, sessionId);
  }, [agent, isAgentReady]);

  return {
    agent,
    isAgentReady,
    error,
    sendMessage,
    reconnect: () => initializeAgent(),
  };
}

// Simple mock response generator (fallback)
function mockAgentResponse(text: string, style: string): Promise<string> {
  return new Promise((resolve) => {
    setTimeout(() => {
      const responses = {
        friendly: [
          "I understand you're saying: \u201c" + text + "\u201d. That's an interesting point! " +
          "I'm here to help with anything else you'd like to explore.",
          "Got it! \u201c" + text + "\u201d. Let me think about that for a moment... " +
          "I believe the best way to approach this is to break it down step by step.",
          "I hear you! \u201c" + text + "\u201d. This sounds like something I can definitely help with. " +
          "What specifically would you like me to focus on?",
        ],
        professional: [
          "Understood. \u201c" + text + "\u201d. I'll analyze this and provide a clear, structured response.",
          "Acknowledged. \u201c" + text + "\u201d. Here's my assessment based on the information provided.",
          "Noted. \u201c" + text + "\u201d. I'll address this systematically and provide a thorough response.",
        ],
        casual: [
          "Hey! So you're saying \u201c" + text + "\u201d, right? Cool, I got that. " +
          "What else is on your mind?",
          "Cool, \u201c" + text + "\u201d. I'm on it! What else would you like to tackle?",
          "Alright, \u201c" + text + "\u201d. I'm listening! What do you want to dive into next?",
        ],
        sweet: [
          "Aww, thank you for sharing! \u201c" + text + "\u201d. I'm here for you, always. " +
          "Anything else you'd like to talk about?",
          "That's so sweet! \u201c" + text + "\u201d. I'm glad you told me. I'll take good care of this, " +
          "promise!",
        ],
        witty: [
          "Oh, I love that. \u201c" + text + "\u201d. Let me put on my thinking cap... " +
          "I believe the answer is right there in your question!",
          "Haha, got it! \u201c" + text + "\u201d. I'm your AI, after all. What's next?",
          "Classic! \u201c" + text + "\u201d. I've been expecting this. Let me weave a response... " +
          "And the moral is: you caught me, AI.",
        ],
      };

      const allResponses = Object.values(responses).flat();
      const response = allResponses[Math.floor(Math.random() * allResponses.length)];
      resolve(response);
    }, 1000 + Math.random() * 1000);
  });
}
