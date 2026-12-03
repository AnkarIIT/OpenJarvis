import sys
sys.path.insert(0, r'C:\Codes\\OpenJarvis')

from hermes_api import app
from fastapi.testclient import TestClient

client = TestClient(app)

print('=' * 60)
print('HERMES AI ASSISTANT - VERIFICATION REPORT')
print('=' * 60)

results = []

# 1. Health
resp = client.get('/health')
data = resp.json()
status = data.get('status')
results.append(('GET /health', 'PASS' if resp.status_code == 200 and status == 'healthy' else 'FAIL', 'status=' + status))

# 2. Models
resp = client.get('/models')
data = resp.json()
model_count = len(data.get('models', []))
default = data.get('default')
results.append(('GET /models', 'PASS' if resp.status_code == 200 and model_count >= 1 else 'FAIL', str(model_count) + ' models, default: ' + default))

# 3. Toolsets
resp = client.get('/toolsets')
data = resp.json()
ts_count = len(data.get('toolsets', []))
results.append(('GET /toolsets', 'PASS' if resp.status_code == 200 and ts_count >= 1 else 'FAIL', str(ts_count) + ' toolsets'))

# 4. Chat
resp = client.post('/chat', json={'message': 'Hello!'})
response = resp.json().get('response', '')
results.append(('POST /chat', 'PASS' if resp.status_code == 200 else 'FAIL', 'response=' + response[:50]))

# 5. Memory store
resp = client.post('/memory/store', json={'key': 'verify_key', 'value': 'verify_value', 'session_id': 'test_session'})
store_success = resp.json().get('success')
results.append(('POST /memory/store', 'PASS' if resp.status_code == 200 else 'FAIL', 'success=' + str(store_success)))

# 6. Memory recall
resp = client.post('/memory/recall', json={'key': 'verify_key', 'session_id': 'test_session'})
recall_success = resp.json().get('success')
recall_value = resp.json().get('value')
results.append(('POST /memory/recall', 'PASS' if resp.status_code == 200 and recall_success else 'FAIL', 'success=' + str(recall_success) + ', value=' + str(recall_value)))

# 7. Model select
resp = client.post('/models/select', json={'model': 'anthropic/claude-sonnet-4'})
select_success = resp.json().get('success')
selected_model = resp.json().get('selected_model')
results.append(('POST /models/select', 'PASS' if resp.status_code == 200 and select_success else 'FAIL', 'selected=' + str(selected_model)))

# 8. Profiles
resp = client.get('/profiles')
data = resp.json()
profile_count = len(data.get('profiles', []))
results.append(('GET /profiles', 'PASS' if resp.status_code == 200 else 'FAIL', 'profiles=' + str(profile_count)))

# 9. Toolsets enable
resp = client.post('/toolsets/enable', json={'names': ['terminal'], 'session_id': 'test_session'})
enable_success = resp.json().get('success')
enabled = resp.json().get('enabled_toolsets')
results.append(('POST /toolsets/enable', 'PASS' if resp.status_code == 200 else 'FAIL', 'enabled=' + str(enabled)))

# 10. Stream
resp = client.get('/chat/stream?message=Hello!')
stream_ok = resp.status_code == 200
results.append(('GET /chat/stream', 'PASS' if stream_ok else 'FAIL', 'status=' + str(resp.status_code)))

# Summary
print()
print('SUMMARY')
print('=' * 60)
pass_count = sum(1 for r in results if r[1] == 'PASS')
fail_count = sum(1 for r in results if r[1] == 'FAIL')
print('Total: ' + str(len(results)) + ' tests')
print('Passed: ' + str(pass_count))
print('Failed: ' + str(fail_count))
print()
for name, status, detail in results:
    icon = '✅' if status == 'PASS' else '❌'
    print('  ' + icon + ' ' + name + ': ' + detail)

print()
overall = 'ALL PASS' if fail_count == 0 else 'SOME FAILURES'
print('OVERALL: ' + overall)