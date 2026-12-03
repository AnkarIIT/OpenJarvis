"""Hermes Core - Core agent infrastructure.

Extracted from the main jarvis-agent codebase to provide a reusable foundation.

This package implements the "narrow waist" of Hermes - the minimal core
that is universally needed, with capability living at the edges (plugins,
skills, adapters).

See: https://github.com/nos-research/jarvis-agent for the full project.
"""

__version__ = "0.1.0"

# Core agent interface
from .agent import AIAgent, ConversationResult, ToolCallResult

# Model routing and selection
from .model_router import ModelRouter, FallbackChain, resolve_model_with_fallback

# Tool orchestration
from .tool_registry import ToolRegistry, ToolDefinition

# Authentication and session management
from .auth import AuthManager, AuthenticationResult, generate_session_token

# Configuration and constants
from .config import get_hermes_home, get_config_path, HERMES_CONFIG_DEFAULTS

# Exports
from .types import ModelOption, ToolOption, SessionInfo, Message

__all__ = [
    "__version__",
    "AIAgent",
    "ConversationResult",
    "ToolCallResult",
    "ModelRouter",
    "FallbackChain",
    "resolve_model_with_fallback",
    "ToolRegistry",
    "ToolDefinition",
    "AuthManager",
    "AuthenticationResult",
    "generate_session_token",
    "get_hermes_home",
    "get_config_path",
    "HERMES_CONFIG_DEFAULTS",
    "ModelOption",
    "ToolOption",
    "SessionInfo",
    "Message",
]