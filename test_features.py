import sys
sys.path.insert(0, r'C:\Codes\\OpenJarvis')

from hermes_api import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Test search in chat
resp = client.post('/chat', json={'message': 'search for Python tutorials'})
print(f'Search chat: Status={resp.status_code}')
print(f'Response: {resp.json().get("response", "")[:200]}')

# Test file operations
resp = client.post('/chat', json={'message': 'read this file'})
print(f'File chat: Status={resp.status_code}')
print(f'Response: {resp.json().get("response", "")[:200]}')

# Test code request
resp = client.post('/chat', json={'message': 'write python code for fibonacci'})
print(f'Code chat: Status={resp.status_code}')
print(f'Response: {resp.json().get("response", "")[:200]}')

# Test image generation
resp = client.post('/chat', json={'message': 'generate an image of a cat'})
print(f'Image chat: Status={resp.status_code}')
print(f'Response: {resp.json().get("response", "")[:200]}')

# Test model selection
resp = client.post('/models/select', json={'model': 'anthropic/claude-sonnet-4'})
print(f'Model select: Status={resp.status_code}, Success={resp.json().get("success")}')

# Test memory store/recall
resp = client.post('/memory/store', json={'key': 'test_key', 'value': 'test_value', 'session_id': 'session-1794903958'})
print(f'Memory store: Status={resp.status_code}, Success={resp.json().get("success")}')

resp = client.post('/memory/recall', json={'key': 'test_key', 'session_id': 'session-1794903958'})
print(f'Memory recall: Status={resp.status_code}, Success={resp.json().get("success")}, Value={resp.json().get("value")}')

# Test toolsets enable
resp = client.post('/toolsets/enable', json={'names': ['terminal', 'skills'], 'session_id': 'session-1794903958'})
print(f'Toolsets enable: Status={resp.status_code}, Enabled={resp.json().get("enabled_toolsets")}')

# Test toolsets disable
resp = client.post('/toolsets/disable', json={'names': ['terminal'], 'session_id': 'session-1794903958'})
print(f'Toolsets disable: Status={resp.status_code}, Disabled={resp.json().get("disabled_toolsets")}')

# Test profiles
resp = client.get('/profiles')
print(f'Profiles: Status={resp.status_code}, Count={len(resp.json().get("profiles", []))}')

# Test stream
resp = client.get('/chat/stream?message=Hello!')
print(f'Stream: Status={resp.status_code}, Body={resp.json()}')