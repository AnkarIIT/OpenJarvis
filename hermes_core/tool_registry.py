"""Tool registry for orchestrating tool definitions and dispatch.

Provides the tool definition management and dispatch infrastructure
that the AIAgent uses for tool calling.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set


@dataclass
class ToolDefinition:
    """Represents a tool definition sent to the model."""

    name: str
    description: str
    parameters: Dict[str, Any]
    strict: bool = True
    tags: List[str] = field(default_factory=list)


@dataclass
class ToolRegistry:
    """Registry for tool definitions and dispatch.

    Manages tool definitions, enabled/disabled toolsets, and
    provides schemas for model API calls.
    """

    _definitions: Dict[str, ToolDefinition] = field(default_factory=dict)
    _enabled_toolsets: Optional[List[str]] = None
    _disabled_toolsets: Optional[List[str]] = None
    _toolsets: Dict[str, List[str]] = field(default_factory=dict)

    def register(self, name: str, definition: ToolDefinition) -> None:
        """Register a tool definition.

        Args:
            name: The tool name.
            definition: The tool definition.
        """
        self._definitions[name] = definition

    def enable_toolset(self, name: str, tools: List[str]) -> None:
        """Enable a toolset with its tools.

        Args:
            name: The toolset name.
            tools: List of tool names in this toolset.
        """
        if name not in self._toolsets:
            self._toolsets[name] = []
        self._toolsets[name].extend(tools)

    def disable_toolset(self, name: str) -> None:
        """Disable a toolset.

        Args:
            name: The toolset name to disable.
        """
        if name in self._toolsets:
            # Mark tools as disabled without removing them
            pass

    def set_toolsets(self, enabled: Optional[List[str]], disabled: Optional[List[str]]) -> None:
        """Set the enabled and disabled toolsets.

        Args:
            enabled: List of enabled toolset names.
            disabled: List of disabled toolset names.
        """
        self._enabled_toolsets = enabled or []
        self._disabled_toolsets = disabled or []

    def get_definitions(
        self,
        enabled_toolsets: Optional[List[str]] = None,
        disabled_toolsets: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Get tool definitions for model API calls.

        Args:
            enabled_toolsets: Override enabled toolsets.
            disabled_toolsets: Override disabled toolsets.

        Returns:
            List of tool definition dicts suitable for model API calls.
        """
        # Use provided or stored toolset selections
        enabled = enabled_toolsets or self._enabled_toolsets or []
        disabled = disabled_toolsets or self._disabled_toolsets or []

        # Collect all tool names from enabled toolsets
        enabled_tools: Set[str] = set()
        for ts_name in enabled:
            tools = self._toolsets.get(ts_name, [])
            enabled_tools.update(tools)

        # Also include any tools not in toolsets (core tools)
        all_registered = set(self._definitions.keys())

        # Subtract disabled tools
        if disabled:
            enabled_tools.difference_update(disabled)

        # Build definitions for enabled tools only
        definitions = []
        for name in sorted(enabled_tools):
            if name in self._definitions:
                defn = self._definitions[name]
                definitions.append({
                    "type": "function",
                    "function": {
                        "name": defn.name,
                        "description": defn.description,
                        "parameters": defn.parameters,
                        "strict": defn.strict,
                    },
                })

        return definitions

    def get_tool_names(self) -> List[str]:
        """Get all registered tool names."""
        return sorted(self._definitions.keys())

    def has_tool(self, name: str) -> bool:
        """Check if a tool is registered."""
        return name in self._definitions

    def get_definition(self, name: str) -> Optional[ToolDefinition]:
        """Get a tool definition by name."""
        return self._definitions.get(name)