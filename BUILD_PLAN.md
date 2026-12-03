# Building Hermes AI Assistant System

## Immediate Action Plan (Weeks 1-4)

### Week 1: Core Extraction & API Foundation

#### 1.1 Extract Core Agent Package
Create `hermes_core/` as a standalone Python package with the essential agent functionality.

**Files to create/move:**
- `hermes_core/__init__.py` - Package init with version
- `hermes_core/agent.py` - AIAgent class (extracted from `run_agent.py`)
- `hermes_core/model_tools.py` - Tool discovery and dispatch (extracted from `model_tools.py`)
- `hermes_core/compression.py` - Context compression system
- `hermes_core/memory.py` - Memory management
- `hermes_core/turn_loop.py` - Conversation turn loop

**Key extractions from existing code:**
- `AIAgent` class without the heavy mixin dependencies
- `handle_function_call()` - tool dispatch logic
- `get_tool_definitions()` - tool schema generation
- Context compression facade

#### 1.2 Build REST API Layer
Create `hermes_api/` FastAPI application.

**Endpoints to implement:**
```
POST /auth/login          - User authentication
POST /auth/register       - User registration
GET /auth/me              - Get current user profile
POST /chat                - Send message (streaming)
GET /chat/history         - Get conversation history
GET /models               - List available models
POST /models/select       - Select model for session
GET /toolsets             - List available toolsets
POST /toolsets/enable     - Enable toolset(s)
POST /toolsets/disable    - Disable toolset(s)
GET /profiles             - List user profiles
POST /profiles/switch     - Switch profile
POST /profiles/create     - Create new profile
POST /profiles/delete     - Delete profile
GET /status               - Service status
WS /ws/{session_id}       - WebSocket connection for real-time
```

**API Structure:**
```python
# hermes_api/main.py
from fastapi import FastAPI, Depends, WebSocket, WebSocketDisconnect
from hermes_core.agent import AIAgent
from hermes_core.model_tools import get_tool_definitions

app = FastAPI(title="Hermes AI API")

# Dependency: get or create agent instance per session
agent_sessions = {}

def get_agent(session_id: str) -> AIAgent:
    if session_id not in agent_sessions:
        agent_sessions[session_id] = AIAgent()
    return agent_sessions[session_id]

@app.post("/chat")
async def chat(message: str, session_id: str, model: str = None):
    agent = get_agent(session_id)
    # Route through agent
    result = agent.run_conversation(message, model=model)
    return result

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Handle real-time message
            result = await handle_chat_data(data, session_id)
            await websocket.send_text(json.dumps(result))
    except WebSocketDisconnect:
        pass
```

#### 1.3 Set Up User & Session Management
Create `hermes_auth/` for authentication.

**Components:**
- JWT token generation/validation
- Password hashing (bcrypt)
- Session storage (Redis or SQLite)
- Profile management

**User model:**
```python
class User(Base):
    id: str (UUID)
    email: str (unique)
    password_hash: str
    created_at: datetime
    profiles: List[Profile]  # One-to-many
```

#### 1.4 Database Schema (SQLite per user)
```sql
-- users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- profiles table  
CREATE TABLE profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    name TEXT NOT NULL DEFAULT 'default',
    jarvis_home_path TEXT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- sessions table
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER REFERENCES profiles(id),
    session_id TEXT UNIQUE NOT NULL,
    model TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

### Week 2: API Enhancements & Tool System

#### 2.1 Enhance Model Router
Create smart model selection based on:
- Cost per token
- Context length availability
- Capability matching (vision, code, reasoning)
- Provider reliability history
- User's configured fallback chain

**Router logic:**
```python
def select_model(user_preferences, available_providers, context_length, task_type):
    # Priority order:
    # 1. Explicit user choice
    # 2. Best cost/quality ratio for task type
    # 3. Fallback chain if primary unavailable
    # 4. Cheapest capable model as last resort
    pass
```

#### 2.2 Tool System API
Enhance tool definitions endpoint with:
- Real-time availability checking
- Check_fn status (credential gating)
- Dynamic schema rewrites
- Per-session toolset filtering

**New endpoints:**
```
GET /tools/available      - All tools with availability status
GET /tools/definition/{name} - Tool schema with rewrites
POST /tools/test/{name}   - Test tool execution (dry run)
GET /toolsets/{name}      - Get toolset info + resolved tools
```

#### 2.3 Context Compression API
```
/compression/status     - Get compression settings
POST /compression/trigger - Manually trigger compression
GET /compression/history  - Compression history per session
```

---

### Week 3: Frontend Foundation (Web)

#### 3.1 React Application Setup
Create `hermes-web/` React + TypeScript app.

**App Structure:**
```
hermes-web/
├── src/
│   ├── components/
│   │   ├── ChatWindow/
│   │   ├── MessageList/
│   │   ├── InputBar/
│   │   ├── ToolSelector/
│   │   ├── ModelPicker/
│   │   └── ProfileSwitcher/
│   ├── hooks/
│   │   ├── useChat/
│   │   ├── useAuth/
│   │   ├── useModels/
│   │   ├── useToolsets/
│   │   └── useSessions/
│   ├── api/
│   │   └── apiClient.ts  - Axios instance with auth
│   ├── contexts/
│   │   ├── AuthContext.tsx
│   │   └── SessionContext.tsx
│   ├── pages/
│   │   ├── Login.tsx
│   │   ├── Register.tsx
│   │   ├── Chat.tsx
│   │   ├── Dashboard.tsx
│   │   └── ProfileManagement.tsx
│   ├── styles/
│   │   └── tailwind.config.js
│   ├── App.tsx
│   └── main.tsx
├── package.json
├── tsconfig.json
└── vite.config.ts
```

#### 3.2 Core UI Components

**ChatWindow:**
- Message bubble component (supports tool results, images, etc.)
- Scroll auto-to-bottom
- Typing indicator support
- Message search/filter

**InputBar:**
- Text input with ⌘Enter send
- Attachment (file/image) support
- Quick commands (/, /model, /tools, /skills)
- Emoji picker

**ModelPicker:**
- Dropdown of available models
- Provider badges (OpenAI, Anthropic, etc.)
- Context length display
- Cost per token info

**ToolSelector:**
- Multi-select checkboxes
- Toolset presets (coding, safe, research, etc.)
- Search within tools

#### 3.3 API Client
```typescript
// src/api/apiClient.ts
import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  withCredentials: true,
});

// Add auth token interceptor
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('hermes_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const endpoints = {
  auth: {
    login: (creds) => api.post('/auth/login', creds),
    register: (data) => api.post('/auth/register', data),
    me: () => api.get('/auth/me'),
  },
  chat: {
    send: (sessionId, message) => api.post(`/chat?session_id=${sessionId}`, { message }),
    history: (sessionId) => api.get(`/chat/history?session_id=${sessionId}`),
  },
  models: {
    list: () => api.get('/models'),
    select: (modelId, sessionId) => 
      api.post(`/models/select`, { model: modelId, session_id: sessionId }),
  },
  toolsets: {
    list: () => api.get('/toolsets'),
    enable: (toolsetName, sessionId) => 
      api.post('/toolsets/enable', { name: toolsetName, session_id: sessionId }),
    disable: (toolsetName, sessionId) => 
      api.post('/toolsets/disable', { name: toolsetName, session_id: sessionId }),
  },
  profiles: {
    list: () => api.get('/profiles'),
    switch: (profileName, sessionId) => 
      api.post('/profiles/switch', { name: profileName, session_id: sessionId }),
  },
};
```

#### 3.4 WebSocket Integration
```typescript
// src/hooks/useWebSocket.ts
import { useEffect, useState } from 'react';

export function useWebSocket(sessionId: string) {
  const [messages, setMessages] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/${sessionId}`);
    wsRef.current = ws;

    ws.onopen = () => setIsConnected(true);
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setMessages(prev => [...prev, data]);
    };
    ws.onclose = () => setIsConnected(false);
    ws.onerror = () => setIsConnected(false);

    return () => {
      ws.close();
    };
  }, [sessionId]);

  return { messages, isConnected, ref: wsRef };
}
```

---

### Week 4: Desktop & Mobile Foundations

#### 4.1 Desktop App (Electron)
Create `hermes-desktop/` Electron application.

**Package.json basics:**
```json
{
  "name": "hermes-desktop",
  "version": "1.0.0",
  "main": "dist-electron/main.js",
  "scripts": {
    "dev": "electron-vite dev",
    "build": "electron-vite build",
    "postinstall": "electron-builder install-icons --default",
    "dist": "electron-builder"
  },
  "dependencies": {
    "electron": "^31.0.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  },
  "devDependencies": {
    "electron-vite": "^1.0.0",
    "@vitejs/plugin-react": "^4.2.0",
    "typescript": "^5.2.0"
  }
}
```

**Main process entry:**
```javascript
// dist-electron/main.js
const { app, BrowserWindow, ipcMain } = require('electron');
const hermesAPI = require('./hermes-api');

let mainWindow;

app.whenReady().then(() => {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      enableRemoteModule: false,
    },
  });

  mainWindow.loadURL('http://localhost:5173');
  
  // IPC handlers
  ipcMain.handle('hermes:chat', async (event, data) => {
    // Call backend API
    const response = await hermesAPI.chat(data.message, data.sessionId);
    return response;
  });
  
  // ... other IPC handlers
});
```

**Preload script (bridge between Electron and renderer):**
```javascript
// preload.js
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('hermes, {
  chat: (message: string) => 
    ipcRenderer.invoke('hermes:chat', { message }),
  getModels: () => ipcRenderer.invoke('hermes:get-models'),
  selectModel: (model) => ipcRenderer.invoke('hermes:select-model', model),
  // ... other functions
});
```

**Renderer process (Renderer → IPC → Main → Backend):**
```javascript
// In renderer (Chat component)
const sendMessage = async (message) => {
  const result = await window.hermes.chat(message);
  // Handle response
};
```

#### 4.2 Mobile App Core (React Native)
Create `hermes-mobile/` React Native app.

**Project structure:**
```
hermes-mobile/
├── android/    - Android native project
├── ios/        - iOS native project  
├── src/
│   ├── App.tsx     - Root component
│   ├── navigation/ - React Navigation config
│   ├── screens/
│   │   ├── ChatScreen.tsx
│   │   ├── ProfileScreen.tsx
│   │   ├── ModelsScreen.tsx
│   │   └── SkillsScreen.tsx
│   ├── api/
│   │   └── apiClient.ts
│   └── hooks/
       ├── useChat.ts
       ├── useAuth.ts
       └── useWebSocket.ts
```

**Package.json basics:**
```json
{
  "name": "hermes-mobile",
  "version": "1.0.0",
  "main": "expo-router/entry",
  "scripts": {
    "start": "expo start",
    "android": "expo run:android",
    "ios": "expo run:ios",
    "web": "expo start --web"
  },
  "dependencies": {
    "react": "18.2.0",
    "react-native": "0.73.4",
    "expo": "~51.0.0",
    "expo-router": "^3.0.0",
    "@react-native-async-storage/async-storage": "1.21.0"
  }
}
```

**Key React Native features to implement:**
1. **Push notifications** via Firebase Cloud Messaging
2. **Biometric auth** (Face ID/Touch ID on iOS, Fingerprint on Android)
3. **Offline storage** with AsyncStorage
4. **Background fetch** for new messages
5. **SafeAreaView** for notched phones
6. **React Native Paper** for consistent UI components

#### 4.3 Cross-Platform Sharing
**Core shared code:**
- API client (same as web)
- TypeScript types/models
- Business logic (chat handling, model routing)
- Utility functions

**Platform-specific:**
- iOS: Biometric integration, Share Extension, WidgetKit
- Android: Firebase Messaging, App Widget, BiometricPrompt
- Desktop: System notifications, global hotkeys, file associations

---

## 📊 Progress Tracking

### Milestone 1 (End of Week 1): ✅ Core API + Auth
- [ ] hermes_core package extracted
- [ ] FastAPI app running with basic endpoints
- [ ] User authentication (login/register)
- [ ] Session management (create/list sessions)
- [ ] Basic chat endpoint working

### Milestone 2 (End of Week 2): ✅ Tool + Model System
- [ ] Model router working (select between providers)
- [ ] Tool definitions API operational
- [ ] Toolset enable/disable per session
- [ ] Context compression endpoint
- [ ] WebSocket broadcasting basic

### Milestone 3 (End of Week 3): ✅ Web Interface
- [ ] React app running
- [ ] Login/registration pages
- [ ] Chat interface with message rendering
- [ ] Model selector dropdown
- [ ] Toolset toggles
- [ ] Profile switcher
- [ ] Real-time updates via WebSocket

### Milestone 4 (End of Week 4): ✅ Desktop + Mobile Foundations
- [ ] Electron app loads React interface
- [ ] Electron IPC working (chat, models, settings)
- [ ] React Native Expo project running
- [ ] Mobile API client functional
- [ ] Basic navigation between screens
- [ ] Authentication state persistence

---

## 🔧 Development Commands

### Starting the Full Stack

**Backend (hermes_api):**
```bash
cd hermes_api
uvicorn main:app --reload --port 8000
```

**Frontend (hermes-web):**
```bash
cd hermes-web
npm install
npm run dev  # Vite dev server on http://localhost:5173
```

**Electron Desktop:**
```bash
cd hermes-desktop
npm install
npm run dev  # electron-vite dev
```

**React Native Mobile:**
```bash
cd hermes-mobile
npm install
npx expo start  # Opens Expo Dev Tools
```

---

## 📦 Dependencies Summary

### Backend (Python)
```toml
# pyproject.toml additions
dependencies = [
  "fastapi>=0.104.0,<1",
  "uvicorn[standard]>=0.31.0,<1",
  "python-jose[cryptography]>=3.3.0",
  "passlib[bcrypt]>=1.7.4",
  "pydantic>=2.5.0",
  "redis>=5.0.1",        # Session/cache storage
  "sqlalchemy>=2.0.24", # Optional: PostgreSQL
]
```

### Frontend (Web)
```json
// package.json
"dependencies": {
  "react": "^18.2.0",
  "react-dom": "^18.2.0", 
  "react-router-dom": "^6.22.0",
  "axios": "^1.7.2",
  "zod": "^3.23.8",
  "tailwindcss": "^3.4.1",
  "autoprefixer": "^10.4.17",
  "socket.io-client": "^4.7.5",
}
"devDependencies": {
  "vite": "^5.2.8",
  "@vitejs/react": "^1.6.4",
  "typescript": "^5.2.0",
  "@types/node": "^20.12.12",
}
```

### Mobile (React Native)
```json
// hermes-mobile/package.json
"dependencies": {
  "react": "18.2.0",
  "react-native": "0.73.4",
  "expo": "~51.0.0",
  "expo-router": "^3.0.0",
  "@react-native-async-storage/async-storage": "1.21.0",
  "expo-websocket": "^2.0.0",      # WS support
  "expo-firebase-messaging": "^13.0.0", # Push notifications
  "react-native-biometrics": "^4.0.0",   # Face ID / fingerprint
  "@paperbrush/react-native-paper": "^5.0.0", # UI components
}
"devDependencies": {
  "typescript": "^5.2.0",
  "@types/react": "^18.2.68",
  "@types/react-native": "^0.73.10",
  "expo-start": "~4.0.1",
}
```

---

## ⚠️ Realistic Timeline & Scope

**4 weeks gets you to: "MVP Web Interface + API"**
- Chat with AI agent from browser
- Model selection and switching
- Toolset enable/disable
- User login/account creation
- Session persistence

**Additional 4 weeks gets you to: "Desktop + Mobile wrappers"**
- Electron desktop app (same web content in Electron shell)
- React Native mobile app (iOS + Android)
- Basic push notifications
- Offline message caching

**Full feature set (8-12 more weeks):**
- Advanced real-time features
- Skill management UI
- Payment/subscription integration
- Enhanced UI/UX across all platforms
- Platform-specific native features
- Comprehensive testing and deployment

---

## 🚀 Immediate Next Step

**Execute: Create the directory structure and first files**

Let me start by creating the foundational structure:
<tool_call>
<function=shell>
<parameter=command>
mkdir -p "C:\Codes\OpenJarvis\hermes_core" "C:\Codes\OpenJarvis\hermes_api" "C:\Codes\OpenJarvis\hermes_web" "C:\Codes\OpenJarvis\hermes_desktop" "C:\Codes\OpenJarvis\hermes_mobile"