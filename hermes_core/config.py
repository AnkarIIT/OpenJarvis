"""Hermes Core configuration.

Provides configuration accessor functions that are profile-aware
and home-directory based, following the patterns from the main
jarvis-agent codebase.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, Any


def get_hermes_home() -> Path:
    """Get the Hermes home directory.

    Returns the user's Hermes data directory, typically
    ``~/.hermes``. Profile-aware when used with the profile system.

    Returns:
        Path to the Hermes home directory.
    """
    home = Path.home() / ".hermes"
    home.mkdir(parents=True, exist_ok=True)
    return home


def get_config_path() -> Path:
    """Get the configuration file path.

    Returns:
        Path to the config.yaml file.
    """
    return get_hermes_home() / "config.yaml"


def get_env_path() -> Path:
    """Get the .env file path.

    Returns:
        Path to the .env file.
    """
    return get_hermes_home() / ".env"


def load_config() -> Dict[str, Any]:
    """Load the configuration from config.yaml.

    Returns:
        Dictionary of configuration values, or empty dict if not found.
    """
    from yaml import safe_load

    config_path = get_config_path()
    if config_path.exists():
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return safe_load(f) or {}
        except Exception:
            return {}
    return {}


def get_config_value(key: str, default: Any = None) -> Any:
    """Get a specific configuration value.

    Args:
        key: The configuration key to look up.
        default: Default value if key is not found.

    Returns:
        The configuration value or default.
    """
    config = load_config()
    keys = key.split(".")
    value = config
    for k in keys:
        if isinstance(value, dict) and k in value:
            value = value[k]
        else:
            return default
    return value if not callable(value) else default


HERMES_CONFIG_DEFAULTS: Dict[str, Any] = {
    "model": "",
    "provider": "",
    "api_key": "",
    "base_url": "",
    "max_iterations": 500,
    "temperature": 0.7,
    "timeout_seconds": 60,
    "oauth_providers": "",  # Comma-separated list of configured OAuth providers
    "oauth_redirect_uris": "",  # Comma-separated redirect URIs
    "session_persistence": True,  # Whether to persist sessions to DB
}