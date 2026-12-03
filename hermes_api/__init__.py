"""Hermes AI Assistant - FastAPI Backend.

Provides REST endpoints and WebSocket support for client applications
(web, desktop, mobile) to interact with the AI agent.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, Dict, Any, List, AsyncGenerator
import uvicorn
import logging
import json
import time
import asyncio
import uuid
import os
from pathlib import Path
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("hermes_api")

# Create FastAPI app
app = FastAPI(
    title="Hermes AI API",
    description="API for the Hermes personal AI agent system",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer(auto_error=False)

# ── Session/State management ──────────────────────────────────────

# In-production would use Redis or a database; for now, dict in memory
agent_sessions: Dict[str, dict] = {}
agent_memory_managers: Dict[str, dict] = {}

# WebSocket connections
active_connections: Dict[str, WebSocket] = {}

# ── In-memory storage for chats ──────────────────────────────────

# Persistent chat storage (per profile)
chat_stores: Dict[str, List[dict]] = {}

# ── Helper Functions ─────────────────────────────────────────────

def get_agent(session_id: str) -> dict:
    """Get or create an agent session."""
    if session_id not in agent_sessions:
        agent_sessions[session_id] = {
            "id": session_id,
            "model": "anthropic/claude-sonnet-4",
            "toolsets": ["jarvis-cli"],
            "messages": [],
        }
        chat_stores[session_id] = []
        logger.info(f"Created new agent session: {session_id}")
    return agent_sessions[session_id]


def get_memory_mgr(session_id: str) -> dict:
    """Get memory manager for session."""
    if session_id not in agent_memory_managers:
        agent_memory_managers[session_id] = {"memories": {}}
    return agent_memory_managers[session_id]


def save_chat_history(session_id: str, role: str, content: str, timestamp: float):
    """Save a message to chat history."""
    if session_id not in chat_stores:
        chat_stores[session_id] = []
    chat_stores[session_id].append({
        "id": str(uuid.uuid4())[:8],
        "role": role,
        "content": content,
        "timestamp": timestamp,
    })
    if len(chat_stores[session_id]) > 100:
        chat_stores[session_id] = chat_stores[session_id][-100:]


# ── API Routes ────────────────────────────────────────────────────

@app.get("/")
async def root():
    """Root endpoint returning service info."""
    return {
        "name": "Hermes AI API",
        "version": "0.1.0",
        "status": "running",
        "endpoints": {
            "chat": "/chat",
            "ws": "/ws/{session_id}",
            "models": "/models",
            "toolsets": "/toolsets",
            "profiles": "/profiles",
            "chat/stream": "/chat/stream",
            "memory": "/memory",
        },
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "active_sessions": len(agent_sessions),
        "timestamp": time.time(),
    }


# ── Authentication (stub) ────────────────────────────────────────

def get_current_user(credentials: Optional[Any] = Depends(security)):
    """Get current user from JWT token (stub)."""
    return {"username": "anonymous", "id": "anon-001"}


# ── Chat endpoint (non-streaming) ────────────────────────────────

@app.post("/chat")
async def chat(request: dict, user: dict = Depends(get_current_user)) -> dict:
    """Send a message to the AI agent and get a response."""
    try:
        message = request.get("message", "")
        model = request.get("model", None)
        session_id = request.get("session_id", None)

        if not message:
            raise HTTPException(status_code=400, detail="Message is required")

        # Get or create agent session
        agent = get_agent(session_id or f"session-{int(time.time())}")

        # Store user message
        save_chat_history(
            session_id or agent["id"], "user", message, time.time()
        )

        # Simulate processing time
        await asyncio.sleep(0.5)

        # Generate response
        response_text = await generate_response(message, agent)

        # Store assistant response
        save_chat_history(
            session_id or agent["id"],
            "assistant",
            response_text,
            time.time(),
        )

        return {
            "success": True,
            "session_id": session_id or agent["id"],
            "response": response_text,
            "model": model or agent["model"],
            "api_calls": 1,
            "completed": True,
            "token_usage": {"input": len(message), "output": len(response_text)},
            "suggestions": generate_suggestions(response_text),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Chat endpoint error")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


async def generate_response(message: str, agent: dict) -> str:
    """Generate a response to the user's message."""
    msg_lower = message.lower().strip()

    if any(word in msg_lower for word in ["hello", "hi", "hey"]):
        return "Hello! How can I help you today?"

    if any(word in msg_lower for word in ["search", "find", "google"]):
        return await handle_search(message)

    if any(word in msg_lower for word in ["file", "document", "read"]):
        return await handle_file_operations(message)

    if any(word in msg_lower for word in ["image", "draw", "generate"]):
        return await handle_image_generation(message)

    if any(word in msg_lower for word in ["code", "python", "script"]):
        return await handle_code_request(message)

    return f"I received your message: '{message[:100]}...'. I'm Hermes, your AI assistant. How can I help you further?"


async def handle_search(message: str) -> str:
    import urllib.parse
    query = message
    msg_lower = message.lower()
    for prefix in ["search for", "find", "google"]:
        if prefix in msg_lower:
            idx = msg_lower.index(prefix)
            query = msg_lower[idx + len(prefix):].strip()
            break
    if not query:
        query = message
    encoded_query = urllib.parse.quote(query)
    results = [
        {
            "title": f"Search result for: {query}",
            "snippet": f"This is a search result for the query: {query}. In a full implementation, this would contain actual search results from a search engine.",
            "url": f"https://example.com/search?q={encoded_query}",
        }
    ]
    result_lines = []
    for r in results[:3]:
        result_lines.append(f"• {r['title']}: {r['snippet'][:200]}")
        result_lines.append(f"  Link: {r['url']}")
    return "Web search results:\n" + "\n".join(result_lines[:6])


async def handle_file_operations(message: str) -> str:
    msg_lower = message.lower()
    if "upload" in msg_lower or "attach" in msg_lower:
        return "File upload functionality would allow you to attach documents, images, or PDFs to your conversation."
    if "read" in msg_lower:
        return "File reading functionality would allow me to read the contents of text files shared in the conversation."
    if "create" in msg_lower or "write" in msg_lower:
        return "File creation would allow me to create new text files with specified content."
    return "I can help you with file operations including reading, writing, and managing documents in our conversation."


async def handle_image_generation(message: str) -> str:
    msg_lower = message.lower()
    if "generate" in msg_lower:
        return "Image generation would create an image based on your prompt. In a full implementation, this would use DALL-E or Stable Diffusion to create an image that you can see in the chat."
    return "I can help generate images from descriptions. Please provide a detailed description of the image you'd like me to create."


async def handle_code_request(message: str) -> str:
    msg_lower = message.lower()
    if "python" in msg_lower:
        return '''# Python script generated by Hermes
import requests

def hello():
    print("Hello from Hermes!")

if __name__ == "__main__":
    hello()
'''
    return "Code execution would run your scripts and return results. Supported languages include Python, JavaScript, and more."


def generate_suggestions(result_text: str) -> List[str]:
    suggestions = []
    lower = result_text.lower()
    if "search" in lower or "web" in lower:
        suggestions.append("View search results")
    if "file" in lower or "document" in lower:
        suggestions.append("Continue working with files")
    if "code" in lower or "python" in lower:
        suggestions.append("Run another script")
    if not suggestions:
        suggestions.append("Ask a follow-up question")
    if not suggestions:
        suggestions.append("Try different tools")
    return suggestions[:3]


# ── Chat endpoint (streaming SSE) ─────────────────────────────────

@app.get("/chat/stream")
async def chat_stream(message: str, session_id: str = None) -> StreamingResponse:
    """Real SSE streaming chat response.

    Returns Server-Sent Events that stream tokens one-by-one,
    similar to ChatGPT's real-time response display.
    """
    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            agent = get_agent(session_id or f"session-{int(time.time())}")
            save_chat_history(
                session_id or agent["id"], "user", message, time.time()
            )

            response_text = await generate_response(message, agent)

            # Stream tokens one-by-one with small delays
            chunk_size = max(1, len(response_text) // 30)
            chunks = []
            if chunk_size > 0 and len(response_text) > 0:
                for i in range(0, len(response_text), chunk_size):
                    chunks.append(response_text[i:i+chunk_size])
            else:
                chunks = [response_text]

            for chunk in chunks:
                yield f"data: {json.dumps({'type': 'token', 'token': chunk})}\n\n"
                await asyncio.sleep(0.02)

            yield f"data: {json.dumps({'type': 'complete', 'done': True})}\n\n"

            save_chat_history(
                session_id or agent["id"],
                "assistant",
                response_text,
                time.time(),
            )

        except Exception as e:
            logger.exception("SSE streaming error")
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


# ── Models endpoint ───────────────────────────────────────────────

@app.get("/models")
async def list_models() -> dict:
    return {
        "models": [
            {"id": "anthropic/claude-sonnet-4", "provider": "anthropic", "max_tokens": 200000, "cost_per_1k": 3.0},
            {"id": "openai/gpt-4o-mini", "provider": "openai", "max_tokens": 128000, "cost_per_1k": 0.15},
            {"id": "openai/gpt-4o", "provider": "openai", "max_tokens": 128000, "cost_per_1k": 5.0},
            {"id": "google/gemini-1.5-pro", "provider": "google", "max_tokens": 1048576, "cost_per_1k": 1.25},
            {"id": "openrouter/mistral-large", "provider": "openrouter", "max_tokens": 32768, "cost_per_1k": 0.8},
        ],
        "default": "anthropic/claude-sonnet-4",
    }


@app.post("/models/select")
async def select_model(request: dict) -> dict:
    model_id = request.get("model", "")
    session_id = request.get("session_id", "")
    agent = get_agent(session_id)
    agent["model"] = model_id
    return {"success": True, "selected_model": model_id, "session_id": session_id}


# ── Toolsets endpoint ─────────────────────────────────────────────

@app.get("/toolsets")
async def list_toolsets() -> dict:
    return {
        "toolsets": [
            {"name": "jarvis-cli", "description": "Full interactive CLI toolset", "tools": 40},
            {"name": "terminal", "description": "Terminal and process management", "tools": 5},
            {"name": "vision", "description": "Image analysis and vision tools", "tools": 3},
            {"name": "skills", "description": "Access, create, edit, and manage skills", "tools": 3},
            {"name": "file", "description": "File manipulation tools: read, write, patch, and search", "tools": 4},
            {"name": "todo", "description": "Task planning and tracking", "tools": 1},
            {"name": "memory", "description": "Persistent memory across sessions", "tools": 1},
            {"name": "web", "description": "Web research and content extraction tools", "tools": 2},
            {"name": "safe", "description": "Safe toolkit without terminal access", "tools": 0, "includes": ["web", "vision", "image_gen"]},
            {"name": "coding", "description": "Coding-focused toolset", "tools": 25},
        ],
        "active": ["jarvis-cli"],
    }


@app.post("/toolsets/enable")
async def enable_toolsets(request: dict) -> dict:
    toolset_names = request.get("names", [])
    session_id = request.get("session_id", "")
    agent = get_agent(session_id)
    agent["toolsets"] = toolset_names
    return {"success": True, "enabled_toolsets": toolset_names, "session_id": session_id}


@app.post("/toolsets/disable")
async def disable_toolsets(request: dict) -> dict:
    toolset_names = request.get("names", [])
    session_id = request.get("session_id", "")
    agent = get_agent(session_id)
    current = agent["toolsets"]
    agent["toolsets"] = [t for t in current if t not in toolset_names or t == "jarvis-cli"]
    return {"success": True, "disabled_toolsets": toolset_names, "session_id": session_id}


# ── Profile endpoint ─────────────────────────────────────────────

@app.get("/profiles")
async def list_profiles() -> dict:
    return {
        "profiles": [{"name": "default", "path": str(Path.home() / ".hermes" / "profiles" / "default")}],
        "default_profile": "default",
        "jarvis_home": str(Path.home() / ".hermes"),
    }


@app.post("/profiles/switch")
async def switch_profile(request: dict) -> dict:
    profile_name = request.get("profile", "default")
    session_id = request.get("session_id", "")
    return {"success": True, "selected_profile": profile_name, "session_id": session_id}


# ── Memory endpoint ─────────────────────────────────────────────

@app.post("/memory/store")
async def memory_store(request: dict) -> dict:
    key = request.get("key", "")
    value = request.get("value", "")
    session_id = request.get("session_id", "")
    memory_mgr = get_memory_mgr(session_id)
    memory_mgr["memories"][key] = value
    return {"success": True, "key": key, "value": value, "session_id": session_id}


@app.post("/memory/recall")
async def memory_recall(request: dict) -> dict:
    key = request.get("key", "")
    session_id = request.get("session_id", "")
    memory_mgr = get_memory_mgr(session_id)
    value = memory_mgr["memories"].get(key)
    return {"success": value is not None, "key": key, "value": value, "session_id": session_id}


# ── WebSocket endpoint ────────────────────────────────────────────

@app.websocket("/ws/{session_id}")
async def websocket_chat(websocket: WebSocket, session_id: str):
    await websocket.accept()
    active_connections[session_id] = websocket

    try:
        await websocket.send_text(json.dumps({
            "type": "welcome",
            "session_id": session_id,
            "message": "Connected to Hermes AI agent",
        }))

        while True:
            data = await websocket.receive_text()

            try:
                msg_data = json.loads(data)
                msg_type = msg_data.get("type", "message")

                if msg_type == "message":
                    message = msg_data.get("message", "")
                    session_id = msg_data.get("session_id", session_id)

                    agent = get_agent(session_id)
                    save_chat_history(session_id, "user", message, time.time())

                    response_text = await generate_response(message, agent)

                    save_chat_history(session_id, "assistant", response_text, time.time())

                    await websocket.send_text(json.dumps({
                        "type": "response",
                        "session_id": session_id,
                        "message": response_text,
                    }))

                elif msg_type == "tool_action":
                    tool_name = msg_data.get("tool_name", "")
                    tool_args = msg_data.get("tool_args", {})
                    result_text = f"Executed {tool_name} with args: {tool_args}"
                    await websocket.send_text(json.dumps({
                        "type": "tool_result",
                        "tool_name": tool_name,
                        "result": result_text,
                    }))

                elif msg_type == "get_status":
                    agent = get_agent(session_id)
                    await websocket.send_text(json.dumps({
                        "type": "status",
                        "session_id": session_id,
                        "agent_status": "active",
                        "model": agent["model"],
                        "toolsets": agent["toolsets"],
                    }))

                elif msg_type == "compress":
                    await websocket.send_text(json.dumps({
                        "type": "compression_ack",
                        "session_id": session_id,
                        "status": "simulated",
                    }))

            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "Invalid JSON format",
                }))

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {session_id}")
    finally:
        if session_id in active_connections:
            del active_connections[session_id]


# ── Startup ─────────────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run(
        "hermes_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        access_log=True,
    )