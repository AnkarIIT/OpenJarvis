export interface Message {
  id: string;
  role: "user" | "assistant" | "error";
  content: string;
  media?: string[];
  timestamp: string;
  toolCalls?: Array<{
    id: string;
    name: string;
    args: Record<string, unknown>;
  }>;
}

export interface Session {
  id: string;
  title: string;
  createdAt: string;
  updatedAt: string;
  messages: Message[];
  isShared: boolean;
  isArchived: boolean;
  agentName?: string;
}

export interface ChatSession {
  id: string;
  title: string;
  timestamp: string;
  messages: number;
  isArchived: boolean;
}
