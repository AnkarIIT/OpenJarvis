"""
Jarvis AI Backend - Local AI Server (SQLite-backed).

A local AI server for the Jarvis desktop app. Provides a real backend
without depending on Hermes. Chat sessions are persisted to SQLite at
~/.jarvis/chat_history.db (fully local, no telemetry).
"""

import json
import logging
import os
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("jarvis-backend")

APP_NAME = "Jarvis"
APP_VERSION = "1.0.0"
DEFAULT_MODEL = "local"
DEFAULT_PORT = 8765
HOST = "0.0.0.0"

# Local-first storage path (user-configurable via env var).
DB_DIR = Path(os.getenv("JARVIS_DB_DIR", str(Path.home() / ".jarvis")))
DB_PATH = Path(os.getenv("JARVIS_DB_PATH", str(DB_DIR / "chat_history.db")))

# FastAPI app
app = FastAPI(title="Jarvis AI Backend", version=APP_VERSION)

# CORS: allow localhost origins (desktop loads the app from the same origin).
# allow_credentials must stay False when using a wildcard or specific origins
# otherwise FastAPI raises at startup.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8765", "http://127.0.0.1:8765"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------
class ChatRequest(BaseModel):
    message: str
    session_id: str
    model: Optional[str] = None
    agent_name: Optional[str] = None
    provider: Optional[str] = None  # "local", "openai", "anthropic", "gemini"
    openai_key: Optional[str] = ""
    anthropic_key: Optional[str] = ""
    gemini_key: Optional[str] = ""


class ChatResponse(BaseModel):
    response: str
    session_id: str
    model: str
    timestamp: str
    provider: str


class StatusResponse(BaseModel):
    name: str
    version: str
    status: str
    model: str
    timestamp: str
    provider: str


# ---------------------------------------------------------------------------
# SQLite session storage (local-first)
# ---------------------------------------------------------------------------
def _init_db() -> sqlite3.Connection:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            messages TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def get_session_messages(session_id: str) -> list:
    conn = _init_db()
    row = conn.execute(
        "SELECT messages FROM sessions WHERE id = ?", (session_id,)
    ).fetchone()
    conn.close()
    if row is None:
        return []
    try:
        return json.loads(row[0])
    except (json.JSONDecodeError, TypeError):
        return []


def save_session_messages(session_id: str, messages: list) -> None:
    conn = _init_db()
    conn.execute(
        "INSERT OR REPLACE INTO sessions (id, messages) VALUES (?, ?)",
        (session_id, json.dumps(messages)),
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Mock / providers (local AI responses)
# ---------------------------------------------------------------------------
MOCK_RESPONSES = [
    "Hello! I'm {name}. How can I help you today?",
    "That's an interesting question. Let me think about it...",
    "I understand what you're saying. Tell me more about it.",
    "Great! I'm {name} and I'm here to help with anything you need.",
    "I've noted that down. Is there anything else you'd like to discuss?",
    "Thanks for sharing that with me. How can I assist further?",
]


def get_response(
    message: str,
    name: str,
    style: str,
    provider: str = "local",
    openai_key: str = "",
    anthropic_key: str = "",
    gemini_key: str = "",
) -> str:
    """Generate a response using the selected provider or fall back to a mock."""
    import time

    time.sleep(1.0)

    # Resolve provider keys from the request (which may override env vars).
    openai_key = openai_key or os.getenv("OPENAI_API_KEY", "")
    anthropic_key = anthropic_key or os.getenv("ANTHROPIC_API_KEY", "")
    gemini_key = gemini_key or os.getenv("GEMINI_API_KEY", "")

    if openai_key:
        try:
            import httpx

            response = httpx.post(
                "https://api.openai.com/v1/chat/completions",
                json={"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": message}], "max_tokens": 100},
                headers={"Authorization": f"Bearer {openai_key}"},
                timeout=10,
            )
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except Exception as e:
            logger.warning(f"OpenAI API error: {e}")

    if anthropic_key:
        try:
            import httpx

            response = httpx.post(
                "https://api.anthropic.com/v1/messages",
                json={"model": "claude-3-haiku-20240307", "max_tokens": 100, "messages": [{"role": "user", "content": message}]},
                headers={"x-api-key": anthropic_key, "Content-Type": "application/json", "Anthropic-Version": "2023-06-01"},
                timeout=10,
            )
            if response.status_code == 200:
                data = response.json()
                return data["content"][0]["text"]
        except Exception as e:
            logger.warning(f"Anthropic API error: {e}")

    if gemini_key:
        try:
            import httpx

            response = httpx.post(
                "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent",
                json={"contents": [{"parts": [{"text": message}]}]},
                headers={"Content-Type": "application/json"},
                timeout=10,
            )
            if response.status_code == 200:
                data = response.json()
                return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            logger.warning(f"Gemini API error: {e}")

    if style == "friendly":
        response = MOCK_RESPONSES[0]
    elif style == "professional":
        response = "Thank you for your message. I understand your request."
    elif style == "casual":
        response = "Hey! Got your message. What's up?"
    else:
        response = MOCK_RESPONSES[0]

    response = response.replace("{name}", name)
    return response


# ---------------------------------------------------------------------------
# WebSocket
# ---------------------------------------------------------------------------
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Jarvis AI Backend shutting down")


@app.get("/", response_model=StatusResponse)
async def root():
    """Get app status."""
    return StatusResponse(
        name=APP_NAME,
        version=APP_VERSION,
        status="running",
        model=DEFAULT_MODEL,
        timestamp=datetime.now().isoformat(),
    )


@app.get("/api/status")
async def status():
    """Get backend status."""
    return StatusResponse(
        name=APP_NAME,
        version=APP_VERSION,
        status="running",
        model=DEFAULT_MODEL,
        timestamp=datetime.now().isoformat(),
        provider="local",
    )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Handle chat messages (persisted to SQLite)."""
    try:
        session_messages = get_session_messages(request.session_id)
        user_message = {"role": "user", "content": request.message, "timestamp": datetime.now().isoformat()}
        session_messages.append(user_message)

        provider = request.provider or "local"
        response = get_response(
            message=request.message,
            name=request.agent_name or APP_NAME,
            style="friendly",
            provider=provider,
            openai_key=request.openai_key or "",
            anthropic_key=request.anthropic_key or "",
            gemini_key=request.gemini_key or "",
        )
        assistant_message = {"role": "assistant", "content": response, "timestamp": datetime.now().isoformat()}
        session_messages.append(assistant_message)
        save_session_messages(request.session_id, session_messages)

        return ChatResponse(
            response=response,
            session_id=request.session_id,
            model=f"{provider}-model",
            timestamp=datetime.now().isoformat(),
            provider=provider,
        )
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sessions")
async def list_sessions():
    """List all sessions."""
    conn = _init_db()
    rows = conn.execute("SELECT id, messages FROM sessions").fetchall()
    conn.close()
    sessions = []
    for sid, raw in rows:
        try:
            msgs = json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            msgs = []
        sessions.append({
            "id": sid,
            "message_count": len(msgs),
            "updated": msgs[-1]["timestamp"] if msgs else None,
        })
    return {"sessions": sessions}


@app.get("/api/sessions/{session_id}")
async def get_session(session_id: str):
    """Get a specific session."""
    messages = get_session_messages(session_id)
    if not messages:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"id": session_id, "messages": messages}


# OAuth configuration (loaded from environment variables).
OAUTH_CONFIGS = {
    "google": {
        "client_id": os.getenv("GOOGLE_CLIENT_ID", ""),
        "client_secret": os.getenv("GOOGLE_CLIENT_SECRET", ""),
        "redirect_uri": os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8765/callback/google"),
        "scope": "https://www.googleapis.com/auth/cloud-platform https://www.googleapis.com/auth/generativeai",
        "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
    }
}

# OAuth state (CSRF protection) + token storage.
oauth_states = {}  # {state: {provider, redirect_to}}
oauth_tokens = {}  # {provider: {access_token, refresh_token, expires_at, user_email}}


@app.get("/api/oauth/{provider}/start")
async def oauth_start(provider: str):
    """Start OAuth flow for a provider."""
    config = OAUTH_CONFIGS.get(provider)
    if not config:
        raise HTTPException(status_code=400, detail=f"Unsupported provider: {provider} (set the provider env vars)")
    state = str(uuid.uuid4())
    oauth_states[state] = {"provider": provider, "redirect_to": "http://localhost:5174"}
    params = {
        "client_id": config["client_id"],
        "redirect_uri": config["redirect_uri"],
        "response_type": "code",
        "scope": config["scope"],
        "state": state,
    }
    auth_url = f"{config['auth_url']}?{'&'.join(f'{k}={v}' for k, v in params.items())}"
    return {"auth_url": auth_url, "state": state}


@app.get("/api/oauth/{provider}/callback")
async def oauth_callback(provider: str, code: Optional[str] = None, error: Optional[str] = None, state: Optional[str] = None):
    """Handle OAuth callback from provider."""
    if error:
        return {"error": error}
    if not code or not state:
        return {"error": "Missing code or state"}
    if state not in oauth_states:
        return {"error": "Invalid state"}
    config = OAUTH_CONFIGS.get(provider)
    if not config:
        return {"error": f"Unsupported provider: {provider}"}
    try:
        import httpx
        response = httpx.post(
            config["token_url"],
            data={"code": code, "client_id": config["client_id"], "client_secret": config["client_secret"], "redirect_uri": config["redirect_uri"], "grant_type": "authorization_code"},
            timeout=10,
        )
        if response.status_code != 200:
            return {"error": f"Token exchange failed: {response.text}"}
        token_data = response.json()
        access_token = token_data.get("access_token")
        refresh_token = token_data.get("refresh_token")
        expires_in = token_data.get("expires_in", 3600)
        expires_at = datetime.now().timestamp() + expires_in
        oauth_tokens[provider] = {"access_token": access_token, "refresh_token": refresh_token, "expires_at": expires_at}
        user_info = None
        if provider == "google":
            info_response = httpx.get("https://www.googleapis.com/oauth2/v2/userinfo", headers={"Authorization": f"Bearer {access_token}"}, timeout=10)
            if info_response.status_code == 200:
                user_info = info_response.json()
        return {"success": True, "access_token": access_token, "user_info": user_info, "redirect_to": "http://localhost:5174"}
    except Exception as e:
        logger.error(f"OAuth callback error: {e}")
        return {"error": str(e)}


@app.post("/api/oauth/{provider}/refresh")
async def oauth_refresh(provider: str):
    """Refresh OAuth token."""
    token_data = oauth_tokens.get(provider)
    if not token_data:
        raise HTTPException(status_code=404, detail="Token not found")
    if token_data["expires_at"] > datetime.now().timestamp():
        return {"access_token": token_data["access_token"]}
    config = OAUTH_CONFIGS.get(provider)
    if not config:
        raise HTTPException(status_code=400, detail=f"Unsupported provider: {provider}")
    try:
        import httpx
        response = httpx.post(
            config["token_url"],
            data={"refresh_token": token_data["refresh_token"], "client_id": config["client_id"], "client_secret": config["client_secret"], "grant_type": "refresh_token"},
            timeout=10,
        )
        if response.status_code != 200:
            return {"error": "Token refresh failed", "details": response.text}
        token_data = response.json()
        new_access_token = token_data.get("access_token")
        new_refresh_token = token_data.get("refresh_token")
        expires_in = token_data.get("expires_in", 3600)
        token_data["access_token"] = new_access_token
        if new_refresh_token:
            token_data["refresh_token"] = new_refresh_token
        token_data["expires_at"] = datetime.now().timestamp() + expires_in
        return {"access_token": new_access_token}
    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        return {"error": str(e)}


@app.post("/api/oauth/{provider}/revoke")
async def oauth_revoke(provider: str):
    """Revoke OAuth token."""
    oauth_tokens.pop(provider, None)
    return {"success": True}


@app.delete("/api/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session."""
    conn = _init_db()
    conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()
    return {"success": True}


@app.post("/api/sessions/{session_id}/clear")
async def clear_session(session_id: str):
    """Clear a session's messages."""
    save_session_messages(session_id, [])
    return {"success": True}


@app.websocket("/ws")
async def websocket_endpoint(websocket):
    """Handle WebSocket connections."""
    await websocket.accept()
    logger.info("WebSocket connection established")
    try:
        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")
            session_id = data.get("session_id", str(uuid.uuid4()))
            response = get_response(message, "Jarvis", "friendly")
            await websocket.send_json({
                "type": "response",
                "response": response,
                "session_id": session_id,
                "timestamp": datetime.now().isoformat(),
            })
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
    finally:
        await websocket.close()


# API keys loaded from environment variables (.env file or os).
API_KEYS = {
    "openai": os.getenv("OPENAI_API_KEY", ""),
    "anthropic": os.getenv("ANTHROPIC_API_KEY", ""),
    "gemini": os.getenv("GEMINI_API_KEY", ""),
}

HAS_API_KEYS = any(bool(key) for key in API_KEYS.values())

if __name__ == "__main__":
    logger.info(f"Starting {APP_NAME} AI Backend on port {DEFAULT_PORT}")
    logger.info(f"API Keys configured: {HAS_API_KEYS}")
    uvicorn.run(
        "jarvis_backend:app",
        host=HOST,
        port=DEFAULT_PORT,
        reload=False,
        log_level="info",
    )
