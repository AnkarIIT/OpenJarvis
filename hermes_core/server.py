"""Hermes Core API Server.

A FastAPI-based HTTP server providing the Hermes agent's API with
authentication integrated from hermes_core.

Usage:
    uvicorn hermes_core.server:app --host 0.0.0.0 --port 8000

Endpoints:
    GET  /api/v1/status          - Server status
    POST /api/v1/token           - Obtain auth token
    GET  /api/v1/auth/me         - Get user info
    POST /api/v1/chat            - Send message to agent
    GET  /api/v1/models          - List models
    POST /api/v1/models/set      - Set model
    GET  /api/v1/tools           - List tools
    POST /api/v1/resolve-model   - Resolve model with fallbacks
    GET  /api/v1/config/defaults - Get config defaults
    POST /api/v1/config/set      - Set config
    GET  /api/v1/health          - Health check
"""

from __future__ import annotations

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from hermes_core.api_routes import router
from hermes_core.auth import AuthManager
from hermes_core.config import HERMES_CONFIG_DEFAULTS

# Create FastAPI app
app = FastAPI(
    title="Hermes Core API",
    description="Hermes Agent Core API with authentication",
    version="0.1.0",
    # OpenAPI schema can be cached per-conversation; don't rebuild mid-conversation
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    openapi_url="/api/v1/openapi.json",
)

# Add CORS middleware - configure based on deployment context
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


def run_server(
    host: str = "0.0.0.0",
    port: int = 8000,
    log_level: str = "info",
) -> None:
    """Run the Hermes Core API server.

    Args:
        host: Host address to bind to.
        port: Port number to listen on.
        log_level: Logging level.
    """
    uvicorn.run(
        "hermes_core.server:app",
        host=host,
        port=port,
        log_level=log_level,
        access_log=True,
    )


if __name__ == "__main__":
    run_server()