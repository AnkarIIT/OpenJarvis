import sys
sys.path.insert(0, r'C:\Codes\\OpenJarvis')

from hermes_api import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Test health
resp = client.get('/health')
print(f'Health: Status={resp.status_code}, Body={resp.json()}')

# Test models
resp = client.get('/models')
print(f'Models: Status={resp.status_code}, Models={len(resp.json().get("models", []))}')

# Test chat
resp = client.post('/chat', json={'message': 'Hello!'})
print(f'Chat: Status={resp.status_code}, Response={resp.json().get("response", "")[:80]}')

# Test chat stream
resp = client.get('/chat/stream?message=Hello%20!')
print(f'Stream: Status={resp.status_code}, Body={resp.json()}')