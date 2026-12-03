"""Simple type definitions for Hermes Core.

Core type aliases and data structures used across the hermes_core package.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict


class ModelOption(TypedDict, total=False):
    """Model option configuration."""
    name: str
    provider: str
    version: str
    context_length: int
    supports_tools: bool
    supports_reasoning: bool


class ToolOption(TypedDict, total=False):
    """Tool option configuration."""
    name: str
    description: str
    parameters: Dict[str, Any]
    required: List[str]


class SessionInfo(TypedDict, total=False):
    """Session information."""
    session_id: str
    user_id: str
    created_at: float
    last_activity: float
    model: str
    provider: str
    status: str


Message = Dict[str, Any]
"""A message in the conversation, represented as a dict with 'role' and 'content' keys."""