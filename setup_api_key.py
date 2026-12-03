#!/usr/bin/env python
import os
from pathlib import Path

# Get the hermes home directory
hermes_home = Path('~/.hermes').expanduser()
hermes_home.mkdir(exist_ok=True, parents=True)

# Create or update .env file
env_path = hermes_home / '.env'
env_content = """# Hermes AI Assistant - API Keys
# OpenRouter API key - get at https://openrouter.ai/keys
OPENROUTER_API_KEY=sk-or-test-key-replace-with-real-key

# Default model
DEFAULT_MODEL=anthropic/claude-sonnet-4

# HermeS Desktop flag
HERMES_DESKTOP=1
"""

env_path.write_text(env_content)
print(".env file created at " + str(env_path))

# Also update config.yaml
config_path = hermes_home / 'config.yaml'
config_content = """# Hermes AI Assistant Configuration
model:
  default: "anthropic/claude-sonnet-4"
  temperature: 0.7
  max_tokens: 4096

provider:
  name: "openrouter"

terminal:
  backend: "local"

compression:
  enabled: true
  threshold: 0.85
  summary_model: "google/gemini-1.5-flash"

logging:
  level: "INFO"

gateway:
  allow_all_users: false
"""

config_path.write_text(config_content)
print("config.yaml created at " + str(config_path))

print("\nConfiguration Complete")
print("You can now test with real LLM responses using:")
print("  python -c \"from hermes_api import app; from fastapi.testclient import TestClient; client = TestClient(app); resp = client.post('/chat', json={'message': 'Hello'})\"")