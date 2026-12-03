"""Core type definitions for Hermes Core.

Shared type aliases and data structures used across the hermes_core package.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

from .types_simple import ModelOption, ToolOption, SessionInfo

# A message in the conversation, represented as a dict with 'role' and 'content' keys.
Message = Dict[str, Any]