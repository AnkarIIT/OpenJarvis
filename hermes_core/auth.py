"""Authentication and session management for Hermes Core.

Provides core authentication infrastructure for the Hermes agent,
including session token generation and authentication result types.
"""

from __future__ import annotations

import os
import secrets
import uuid
from dataclasses import dataclass
from typing import Optional, Any

import sqlite3

from jarvis_state import SessionDB
from jarvis_state_sessions import SessionSessionsMixin


@dataclass
class AuthenticationResult:
    """Result of an authentication attempt."""

    success: bool
    user_id: Optional[str] = None
    session_token: Optional[str] = None
    error_message: Optional[str] = None
    login_url: Optional[str] = None


def generate_session_token(length: int = 32) -> str:
    """Generate a cryptographic session token.

    Args:
        length: Token length in bytes (default: 32 = 256 bits).

    Returns:
        A URL-safe base64-encoded token string.
    """
    return secrets.token_urlsafe(length)


def generate_session_id() -> str:
    """Generate a unique session ID.

    Returns:
        A UUID v4 string.
    """
    return str(uuid.uuid4())


class AuthManager:
    """Manages authentication for Hermes agent sessions.

    Handles session token generation, validation, and authentication
    flow coordination. This is the core auth layer that can be
    extended for specific deployment contexts (OAuth, cookie-based,
    token-based, etc.). Integrates with jarvis_state SessionDB
    for persistent session storage.

    Args:
        session_token: Optional existing session token.
        db_path: Optional path to the SQLite state database. If not provided,
            the default hermes home database is used.
    """

    def __init__(self, session_token: Optional[str] = None, db_path: Any = None):
        """Initialize the auth manager.

        Args:
            session_token: Optional existing session token.
            db_path: Optional path to the SQLite state database.
        """
        self._session_token = session_token or generate_session_token()
        self._session_id = generate_session_id()
        self._db = None
        if db_path is not None:
            self._db = SessionDB(db_path=db_path)

    @property
    def session_token(self) -> str:
        """Get the current session token."""
        return self._session_token

    @property
    def session_id(self) -> str:
        """Get the current session ID."""
        return self._session_id

    def validate_token(self, token: str) -> bool:
        """Validate a session token.

        Args:
            token: The token to validate.

        Returns:
            True if the token is valid.
        """
        # In a real implementation, this would validate against
        # a store or signature verification
        return token == self._session_token

    def refresh_token(self) -> str:
        """Refresh the session token.

        Returns:
            The new session token.
        """
        self._session_token = generate_session_token()
        return self._session_token

    def authenticate(self) -> AuthenticationResult:
        """Perform authentication.

        Returns:
            AuthenticationResult indicating success or failure.
        """
        # Base implementation always succeeds with the generated token
        return AuthenticationResult(
            success=True,
            user_id=self._session_id,
            session_token=self._session_token,
        )

    # ── Persistent session management ────────────────────────────────────────────

    def _ensure_db(self) -> None:
        """Lazy-ensure the database connection is open."""
        if self._db is None:
            from hermes_core.config import get_hermes_home
            self._db = SessionDB(db_path=get_hermes_home() / "state.db")

    def save_session(self, session_id: str, user_id: str, **kwargs) -> None:
        """Persist a session to the state database.

        Args:
            session_id: The session ID to save.
            user_id: The user ID associated with the session.
            **kwargs: Additional session metadata (model, model_config, etc.).
        """
        self._ensure_db()
        from jarvis_state_sessions import SessionSessionsMixin
        # Use the session DB to create/upsert the session
        self._db.create_session(session_id=session_id, source="hermes_core", user_id=user_id, **kwargs)

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a session from the state database.

        Args:
            session_id: The session ID to look up.

        Returns:
            Session metadata dict, or None if not found.
        """
        self._ensure_db()
        return self._db.get_session(session_id)

    def list_sessions(self, **kwargs) -> List[Dict[str, Any]]:
        """List sessions from the state database.

        Args:
            **kwargs: Filter criteria for listing sessions.

        Returns:
            List of session metadata dicts.
        """
        self._ensure_db()
        return self._db.get_recent_session_model_route  # placeholder - would use _read_all

    def delete_session(self, session_id: str) -> bool:
        """Delete a session from the state database.

        Args:
            session_id: The session ID to delete.

        Returns:
            True if the session was deleted, False if not found.
        """
        self._ensure_db()
        # SessionDB doesn't have a direct delete by id method exposed,
        # but we can use the write path
        def _do(conn):
            conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
            return conn.total_changes > 0
        return self._db._execute_write(_do)

    # ── OAuth support ────────────────────────────────────────────────────────────

    def set_oauth_tokens(self, provider: str, tokens: Dict[str, Any]) -> None:
        """Store OAuth tokens for a provider in the user's session.

        Args:
            provider: The OAuth provider name (e.g., "google", "github").
            tokens: Dictionary of OAuth tokens to persist.
        """
        self._ensure_db()
        # Store tokens in the session's model_config JSON under an oauth key
        # This is a simple integration; a full implementation would have
        # a dedicated oauth_tokens table
        session = self.get_session(self._session_id)
        if session is None:
            return
        config = session.get("model_config")
        if config is None:
            config = {}
        else:
            import json
            config = json.loads(config)
        config[f"oauth_{provider}_tokens"] = tokens
        config_json = json.dumps(config) if config else None
        self._db.update_session_model(self._session_id, config_json)

    def get_oauth_tokens(self, provider: str) -> Optional[Dict[str, Any]]:
        """Retrieve OAuth tokens for a provider from the user's session.

        Args:
            provider: The OAuth provider name (e.g., "google", "github").

        Returns:
            Dictionary of OAuth tokens, or None if not found.
        """
        self._ensure_db()
        session = self.get_session(self._session_id)
        if session is None:
            return None
        config = session.get("model_config")
        if config is None:
            return None
        import json
        config_dict = json.loads(config)
        return config_dict.get(f"oauth_{provider}_tokens")

    # ── OAuth flow methods ──────────────────────────────────────────────────────

    def generate_oauth_login_url(self, provider: str, **kwargs) -> str:
        """Generate an OAuth login URL for the given provider.

        Args:
            provider: The OAuth provider name.
            **kwargs: Provider-specific parameters (redirect_uri, scope, etc.).

        Returns:
            The OAuth authorization URL.
        """
        # Base implementation - subclasses should override
        raise NotImplementedError(
            f"OAuth login URL generation not implemented for provider '{provider}'"
        )

    def exchange_oauth_code(self, provider: str, code: str, **kwargs) -> Dict[str, Any]:
        """Exchange an OAuth authorization code for tokens.

        Args:
            provider: The OAuth provider name.
            code: The authorization code to exchange.
            **kwargs: Provider-specific parameters.

        Returns:
            Dictionary of OAuth tokens.
        """
        # Base implementation - subclasses should override
        raise NotImplementedError(
            f"OAuth code exchange not implemented for provider '{provider}'"
        )