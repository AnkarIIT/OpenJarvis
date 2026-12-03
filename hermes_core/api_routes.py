"""API route handlers for the Hermes Core API server.

This module defines the FastAPI routes that provide the Hermes agent's
HTTP API, integrated with hermes_core authentication.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Body, HTTPException, Request, Response, status
from pydantic import BaseModel, Field

from hermes_core.auth import AuthManager, AuthenticationResult, generate_session_token
from hermes_core.model_router import resolve_model_with_fallback


# Create router for API routes
router = APIRouter(prefix="/api/v1", tags=["hermes-core"])


# --- Data Models ---


class Token(BaseModel):
    """Authentication token response."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600


class UserInfo(BaseModel):
    """User information returned by auth endpoints."""
    user_id: str
    session_token: str
    scope: str = ""


class ModelInfo(BaseModel):
    """Model information."""
    model: str
    provider: str
    context_length: Optional[int] = None


class ToolDefinitionOut(BaseModel):
    """Tool definition output."""
    name: str
    description: str
    parameters: Dict[str, Any]


class ChatMessage(BaseModel):
    """A chat message."""
    role: str = "user"
    content: str
    tool_calls: Optional[List[Dict[str, Any]]] = None


class ChatRequest(BaseModel):
    """Request to start/chat."""
    message: str = ""
    system_message: Optional[str] = None
    model: Optional[str] = None


class ModelSetRequest(BaseModel):
    """Request to set model."""
    model: str
    provider: Optional[str] = None


# Request models for auth endpoints
class AuthLoginRequest(BaseModel):
    """Request to initiate OAuth login."""
    provider: str
    redirect_uri: Optional[str] = None


class AuthCallbackRequest(BaseModel):
    """Request to handle OAuth callback."""
    provider: str
    code: str
    state: str


class SaveSessionRequest(BaseModel):
    """Request to persist a session."""
    session_id: str
    user_id: str
    model: Optional[str] = None
    model_config_json: Optional[Dict[str, Any]] = None


class LoadSessionRequest(BaseModel):
    """Request to load a session."""
    session_id: str


# --- API Routes ---


@router.get("/status", response_model=Dict[str, Any])
async def get_status() -> Dict[str, Any]:
    """Get server status and session info."""
    from hermes_core.config import get_hermes_home
    return {
        "status": "ok",
        "hermes_home": str(get_hermes_home()),
    }


@router.post("/token")
async def get_token() -> Token:
    """Obtain authentication token.

    Returns a session token for API access.
    In loopback mode (--insecure), this is freely available.
    In gated mode, additional validation would be required.
    """
    session_token = generate_session_token()
    return Token(access_token=session_token, expires_in=3600)


@router.get("/auth/me")
async def get_auth_me(token: str = "") -> UserInfo:
    """Get current authenticated user info."""
    from hermes_core.auth import AuthManager

    auth = AuthManager(session_token=token)
    result: AuthenticationResult = auth.authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )
    return UserInfo(
        user_id=result.user_id or "",
        session_token=auth.session_token,
        scope="",
    )


@router.post("/chat")
async def chat(
    request: ChatRequest,
    token: str = "",
) -> Dict[str, Any]:
    """Send a message to the agent and get a response."""
    from hermes_core.auth import AuthManager
    from hermes_core.config import HERMES_CONFIG_DEFAULTS
    from hermes_core.agent import AIAgent

    # Authenticate
    auth = AuthManager(session_token=token)
    result: AuthenticationResult = auth.authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    # Create agent with the authenticated session
    agent = AIAgent(
        base_url=HERMES_CONFIG_DEFAULTS["base_url"],
        api_key="",  # Would be from config
        provider="",  # Would be from config
        model=request.model or HERMES_CONFIG_DEFAULTS["model"],
        max_iterations=HERMES_CONFIG_DEFAULTS["max_iterations"],
    )

    # Run conversation
    chat_result = agent.chat(message=request.message, system_message=request.system_message)
    return {
        "final_response": chat_result.final_response,
        "model": agent.get_model(),
        "api_calls": chat_result.api_calls,
        "duration_seconds": chat_result.duration_seconds,
    }


@router.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    token: str = "",
) -> Dict[str, Any]:
    """Send a message to the agent with streaming response."""
    from hermes_core.auth import AuthManager
    from hermes_core.config import HERMES_CONFIG_DEFAULTS
    from hermes_core.agent import AIAgent

    result = AuthManager(session_token=token).authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    agent = AIAgent(
        base_url=HERMES_CONFIG_DEFAULTS["base_url"],
        api_key="",
        provider="",
        model=request.model or HERMES_CONFIG_DEFAULTS["model"],
    )

    # In a full implementation, this would return a streaming response
    # For now, return the same as chat
    chat_result = agent.chat(message=request.message, system_message=request.system_message)
    return {
        "response": chat_result.final_response,
        "messages": [
            {"role": m.role.value, "content": m.content}
            for m in chat_result.messages
        ],
        "api_calls": chat_result.api_calls,
    }


@router.get("/models", response_model=List[ModelInfo])
async def list_models(token: str = "") -> List[ModelInfo]:
    """List available models."""
    from hermes_core.auth import AuthManager
    from hermes_core.config import HERMES_CONFIG_DEFAULTS

    result = AuthManager(session_token=token).authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    # Return configured model info
    model = HERMES_CONFIG_DEFAULTS["model"] or "default-model"
    provider = HERMES_CONFIG_DEFAULTS["provider"] or ""

    return [ModelInfo(model=model, provider=provider)]


@router.post("/models/set")
async def set_model(
    request: ModelSetRequest,
    token: str = "",
) -> Dict[str, str]:
    """Set the active model."""
    from hermes_core.auth import AuthManager
    from hermes_core.config import HERMES_CONFIG_DEFAULTS

    result = AuthManager(session_token=token).authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    # Update config defaults
    HERMES_CONFIG_DEFAULTS["model"] = request.model
    if request.provider:
        HERMES_CONFIG_DEFAULTS["provider"] = request.provider

    return {"status": "ok", "model": request.model}


@router.get("/tools", response_model=List[ToolDefinitionOut])
async def list_tools(token: str = "") -> List[ToolDefinitionOut]:
    """List available tools."""
    from hermes_core.auth import AuthManager
    from hermes_core.tool_registry import ToolRegistry

    result = AuthManager(session_token=token).authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    # Return tool definitions from registry
    tr = ToolRegistry()
    definitions = tr.get_definitions()
    return [
        ToolDefinitionOut(
            name=defn.name,
            description=defn.description,
            parameters=defn.parameters,
        )
        for defn in definitions
    ]


@router.post("/resolve-model")
async def resolve_model_endpoint(
    requested: str = "",
    available: List[str] = [],
    fallback_chain: List[str] = [],
    token: str = "",
) -> Dict[str, str]:
    """Resolve a model with fallback logic."""
    from hermes_core.auth import AuthManager

    result = AuthManager(session_token=token).authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    resolved = resolve_model_with_fallback(
        requested=requested or "gpt-4",
        available=available or ["gpt-4", "gpt-3.5", "claude-2"],
        fallback_chain=fallback_chain or [],
    )

    return {"resolved": resolved, "original": requested or "gpt-4"}


@router.get("/config/defaults")
async def get_config_defaults(token: str = "") -> Dict[str, Any]:
    """Get configuration defaults."""
    from hermes_core.auth import AuthManager
    from hermes_core.config import HERMES_CONFIG_DEFAULTS

    result = AuthManager(session_token=token).authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    return dict(HERMES_CONFIG_DEFAULTS)


@router.post("/config/set")
async def set_config(
    config: Dict[str, Any],
    token: str = "",
) -> Dict[str, Any]:
    """Set configuration values."""
    from hermes_core.auth import AuthManager

    result = AuthManager(session_token=token).authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    # Update config defaults
    for key, value in config.items():
        if key in HERMES_CONFIG_DEFAULTS:
            HERMES_CONFIG_DEFAULTS[key] = value

    return {"status": "ok", "config": dict(HERMES_CONFIG_DEFAULTS)}


@router.get("/sessions", response_model=List[Dict[str, Any]])
async def list_sessions(token: str = "") -> List[Dict[str, Any]]:
    """List sessions (placeholder)."""
    from hermes_core.auth import AuthManager

    result = AuthManager(session_token=token).authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    # Placeholder - would query session DB in production
    return [
        {"id": "session-1", "title": "Session 1", "created": "2026-01-01"},
        {"id": "session-2", "title": "Session 2", "created": "2026-01-15"},
    ]


@router.post("/sessions/{session_id}/resume")
async def resume_session(
    session_id: str,
    token: str = "",
) -> Dict[str, Any]:
    """Resume a session (placeholder)."""
    from hermes_core.auth import AuthManager

    result = AuthManager(session_token=token).authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    return {"status": "ok", "session_id": session_id}


# --- Authentication & OAuth endpoints ---

@router.post("/auth/login", response_model=Dict[str, Any])
async def auth_login(
    request: AuthLoginRequest,
) -> Dict[str, Any]:
    """Initiate OAuth login for the given provider.

    Args:
        provider: The OAuth provider name (e.g., "google", "github").
        redirect_uri: Optional redirect URI for the OAuth callback.

    Returns:
        Dict with login URL and OAuth state.
    """
    from hermes_core.auth import AuthManager

    auth = AuthManager()
    # Generate login URL - in a full implementation, this would be provider-specific
    login_url = f"https://accounts.google.com/o/oauth2/v2/auth"  # placeholder
    return {
        "provider": request.provider,
        "login_url": login_url,
        "state": auth.session_id,
    }


@router.post("/auth/callback", response_model=Dict[str, Any])
async def auth_callback(
    request: AuthCallbackRequest,
) -> Dict[str, Any]:
    """Handle OAuth callback and exchange code for tokens.

    Args:
        provider: The OAuth provider name.
        code: The authorization code from the OAuth flow.
        state: The state token from the login request.

    Returns:
        Dict with authentication result and user info.
    """
    from hermes_core.auth import AuthManager

    auth = AuthManager(session_token=request.state)
    # In a full implementation, exchange the code for tokens
    # For now, return a placeholder result
    result: AuthenticationResult = auth.authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="OAuth authentication failed",
        )

    return {
        "success": True,
        "user_id": result.user_id,
        "session_token": auth.session_token,
        "provider": request.provider,
        "tokens_persisted": False,
    }


@router.get("/auth/me", response_model=UserInfo)
async def get_auth_me_duplicate(token: str = "") -> UserInfo:
    """Get current authenticated user info.

    Args:
        token: Session authentication token.

    Returns:
        UserInfo with current user details.
    """
    from hermes_core.auth import AuthManager

    auth = AuthManager(session_token=token)
    result: AuthenticationResult = auth.authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )
    return UserInfo(
        user_id=result.user_id or "",
        session_token=auth.session_token,
        scope="",
    )


@router.post("/auth/session/save", response_model=Dict[str, Any])
async def save_session(
    request: SaveSessionRequest,
) -> Dict[str, Any]:
    """Persist a session to the state database.

    Args:
        session_id: The session ID to save.
        user_id: The user ID associated with the session.
        model: Optional model name.
        model_config_json: Optional model configuration dict.

    Returns:
        Dict with save status.
    """
    from hermes_core.auth import AuthManager

    auth = AuthManager()
    auth.save_session(
        session_id=request.session_id,
        user_id=request.user_id,
        model=request.model,
        model_config=request.model_config_json,
    )
    return {"status": "ok", "session_id": request.session_id}


@router.post("/auth/session/load", response_model=Dict[str, Any])
async def load_session(
    request: LoadSessionRequest,
) -> Dict[str, Any]:
    """Load a session from the state database.

    Args:
        session_id: The session ID to load.

    Returns:
        Dict with session metadata.
    """
    from hermes_core.auth import AuthManager

    auth = AuthManager()
    session = auth.get_session(request.session_id)
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )
    return {"status": "ok", "session": session}


# Chat completion - the key endpoint for web chat prototype
@router.post("/chat/complete")
async def chat_complete(
    message: str = Body(...),
    system_message: Optional[str] = Body(None),
    model: Optional[str] = Body(None),
    token: str = "",
) -> Dict[str, Any]:
    """Complete a chat message using the AIAgent.

    This is the primary endpoint for web chat prototype integration.
    Takes a message and optional system prompt, returns the agent's
    final response along with metadata.

    Args:
        message: The user message.
        system_message: Optional system prompt.
        model: Optional model override.
        token: Session authentication token.

    Returns:
        Dict with final_response, model used, and api call count.
    """
    from hermes_core.auth import AuthManager
    from hermes_core.config import HERMES_CONFIG_DEFAULTS
    from hermes_core.agent import AIAgent

    # Authenticate
    auth = AuthManager(session_token=token)
    result: AuthenticationResult = auth.authenticate()
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthenticated",
        )

    # Create agent
    agent = AIAgent(
        base_url=HERMES_CONFIG_DEFAULTS["base_url"],
        api_key="",
        provider="",
        model=model or HERMES_CONFIG_DEFAULTS["model"],
        max_iterations=HERMES_CONFIG_DEFAULTS["max_iterations"],
    )

    # Run conversation
    chat_result = agent.chat(message=message, system_message=system_message)

    return {
        "final_response": chat_result.final_response,
        "model": agent.get_model(),
        "api_calls": chat_result.api_calls,
        "duration_seconds": chat_result.duration_seconds,
        "session_id": auth.session_id,
    }


@router.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}