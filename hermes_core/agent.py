"""Core agent types and AIAgent class.

Minimal AIAgent implementation that provides the fundamental conversation loop,
tool calling, and session management infrastructure.
"""

from __future__ import annotations

import json
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union

from .types import ModelOption, ToolOption, Message


class Role(str, Enum):
    """Message role in the conversation."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class ToolCallResult(str, Enum):
    """Result of a tool call execution."""
    SUCCESS = "success"
    ERROR = "error"
    BLOCKED = "blocked"
    SKIPPED = "skipped"


@dataclass
class ToolCall:
    """Represents a tool call from the model."""
    name: str
    arguments: Dict[str, Any]
    call_id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class Message:
    """A message in the conversation history."""
    role: Role
    content: str
    tool_calls: List[ToolCall] = field(default_factory=list)
    tool_call_id: Optional[str] = None
    reasoning: Optional[str] = None


@dataclass
class ConversationResult:
    """Result of running a conversation."""
    final_response: str
    messages: List[Message]
    tool_calls: List[ToolCall] = field(default_factory=list)
    api_calls: int = 0
    duration_seconds: float = 0.0


class IterationBudget:
    """Budget tracker for agent iterations."""

    def __init__(self, max_iterations: int = 500):
        self.max_iterations = max_iterations
        self.remaining: int = max_iterations
        self.used: int = 0
        self.start_time: float = time.time()

    def check_budget(self) -> bool:
        """Check if we have remaining iterations."""
        return self.remaining > 0

    def consume(self, count: int = 1) -> None:
        """Consume budget iterations."""
        self.remaining -= count
        self.used += count


class ModelRouter:
    """Router that selects models with fallback logic."""

    def __init__(self, primary_model: str, fallback_chain: Optional[List[str]] = None):
        self.primary_model = primary_model
        self.fallback_chain = fallback_chain or []

    def get_next_model(self, error: Optional[Exception] = None) -> str:
        """Get the next model to try, with fallback logic."""
        models = [self.primary_model] + self.fallback_chain
        if not models:
            return ""

        # If we have an error, try the next model in the chain
        if error is not None and self.fallback_chain:
            # Rotate: move current primary to end and use next
            models = self.fallback_chain + [self.primary_model]

        return models[0]


class ModelFallbackChain:
    """Manages a chain of models with fallback logic."""

    def __init__(self, primary: str, fallbacks: List[str]):
        self.primary = primary
        self.fallbacks = fallbacks
        self._index = 0

    def next(self) -> str:
        """Get the next model in the fallback chain."""
        model = self.primary if self._index == 0 else self.fallbacks[self._index - 1]
        self._index = min(self._index + 1, len(self.fallbacks))
        return model

    def current(self) -> str:
        """Get the current model."""
        return self.primary if self._index == 0 else self.fallbacks[self._index - 1]


def resolve_model(
    requested: str,
    available: List[str],
    fallback_chain: Optional[List[str]] = None,
) -> str:
    """Resolve a model name, falling back to alternatives if needed."""
    if requested in available:
        return requested

    # Try fallback chain
    candidates = [requested] + (fallback_chain or [])
    for model in candidates:
        if model in available:
            return model

    # Return first available model
    if available:
        return available[0]

    return ""


class AIAgent:
    """Core AI Agent with tool calling capabilities.

    This is the minimal AIAgent implementation providing the conversation loop,
    tool execution, and session management. Platform-specific features (gateway,
    TUI, CLI) build on top of this core.
    """

    def __init__(
        self,
        base_url: str = "",
        api_key: str = "",
        provider: str = "",
        model: str = "",
        max_iterations: int = 500,
        enabled_toolsets: Optional[List[str]] = None,
        disabled_toolsets: Optional[List[str]] = None,
    ):
        self.base_url = base_url
        self.api_key = api_key
        self.provider = provider
        # Set model first, then resolve default if not provided
        if model:
            self.model = model
        else:
            self.model = self._resolve_default_model()
        self.max_iterations = max_iterations
        self.enabled_toolsets = enabled_toolsets or []
        self.disabled_toolsets = disabled_toolsets or []
        self.iteration_budget = IterationBudget(max_iterations)
        self.message_history: List[Message] = []
        self._tool_registry: Optional[ToolRegistry] = None

    def _resolve_default_model(self) -> str:
        """Resolve the default model from config."""
        # In a full implementation, this would load from config.yaml
        return "default-model"

    @property
    def session_id(self) -> str:
        """Get the current session ID."""
        return getattr(self, "_session_id", str(uuid.uuid4()))

    @session_id.setter
    def session_id(self, value: str) -> None:
        self._session_id = value

    def chat(self, message: str, system_message: Optional[str] = None) -> ConversationResult:
        """Send a message to the agent and get a response.

        Args:
            message: The user message.
            system_message: Optional system prompt.

        Returns:
            ConversationResult with the final response and message history.
        """
        messages: List[Message] = []

        # Add system message if provided
        if system_message:
            messages.append(Message(role=Role.SYSTEM, content=system_message))

        # Add user message
        messages.append(Message(role=Role.USER, content=message))

        return self.run_conversation(messages)

    def run_conversation(
        self,
        messages: List[Message],
        max_iterations: Optional[int] = None,
    ) -> ConversationResult:
        """Run the conversation loop with tool calling.

        Args:
            messages: Conversation history starting with system/user messages.
            max_iterations: Maximum number of iterations (overrides default).

        Returns:
            ConversationResult with the final response and message history.
        """
        max_iters = max_iterations or self.max_iterations
        start_time = time.time()
        api_calls = 0

        # Initialize with the provided messages
        conversation_messages = list(messages)

        for iteration in range(max_iters):
            if not self.iteration_budget.check_budget():
                break

            # In a full implementation, this would call the model API
            # For now, we simulate a simple response
            response_content = self._simulate_response(conversation_messages)

            # Check if the response contains tool calls
            # (In full implementation, model returns tool_calls)
            tool_calls = self._extract_tool_calls(response_content)

            if tool_calls:
                # Execute tool calls
                for tool_call in tool_calls:
                    result = self._execute_tool(tool_call)
                    # Add tool result to conversation
                    conversation_messages.append(
                        Message(
                            role=Role.TOOL,
                            content=json.dumps({"result": result}),
                            tool_call_id=tool_call.call_id,
                        )
                    )
                api_calls += len(tool_calls)
                continue
            else:
                # No tool calls, return the response
                final_response = response_content
                duration = time.time() - start_time
                return ConversationResult(
                    final_response=final_response,
                    messages=conversation_messages,
                    api_calls=api_calls,
                    duration_seconds=duration,
                )

        # Max iterations reached
        duration = time.time() - start_time
        return ConversationResult(
            final_response="Maximum iterations reached.",
            messages=conversation_messages,
            api_calls=api_calls,
            duration_seconds=duration,
        )

    def _simulate_response(self, messages: List[Message]) -> str:
        """Simulate a model response (placeholder for actual API call)."""
        # In a real implementation, this would call the model API
        last_user_msg = next(
            (m for m in reversed(messages) if m.role == Role.USER), Message(role=Role.USER, content="")
        )
        return f"Response to: {last_user_msg.content[:50]}..." if last_user_msg.content else "..."

    def _extract_tool_calls(self, response: str) -> List[ToolCall]:
        """Extract tool calls from model response (placeholder)."""
        # In a real implementation, this would parse the model's tool call output
        return []

    def _execute_tool(self, tool_call: ToolCall) -> ToolCallResult:
        """Execute a tool call and return the result.

        Args:
            tool_call: The tool call to execute.

        Returns:
            ToolCallResult indicating success or failure.
        """
        # In a real implementation, this would dispatch to the tool registry
        # For now, return success
        return ToolCallResult.SUCCESS

    def add_tool_registry(self, registry: ToolRegistry) -> None:
        """Add a tool registry for tool execution."""
        self._tool_registry = registry

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """Get tool definitions for the model API call."""
        if self._tool_registry:
            return self._tool_registry.get_definitions(
                enabled_toolsets=self.enabled_toolsets,
                disabled_toolsets=self.disabled_toolsets,
            )
        return []

    def set_model(self, model: str) -> None:
        """Set the model for this agent instance."""
        self.model = model

    def get_model(self) -> str:
        """Get the current model."""
        return self.model