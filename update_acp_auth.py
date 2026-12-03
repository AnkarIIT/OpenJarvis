import os

with open('C:\\Codes\\OpenJarvis\\acp_adapter\\auth.py', 'r') as f:
    content = f.read()

# Replace the hermes references
content = content.replace(
    '"ACP auth helpers — detect and advertise Hermes authentication methods."',
    '"ACP auth helpers — detect and advertise Jarvis authentication methods."'
)
content = content.replace(
    'TERMINAL_SETUP_AUTH_METHOD_ID = "hermes-setup"',
    'TERMINAL_SETUP_AUTH_METHOD_ID = "jarvis-setup"'
)
content = content.replace(
    '"Resolve the active Hermes runtime provider"',
    '"Resolve the active Jarvis runtime provider"'
)
content = content.replace(
    '"Return registry-compatible ACP auth methods for Hermes."',
    '"Return registry-compatible ACP auth methods for Jarvis."'
)
content = content.replace(
    'Authenticate Hermes using the currently configured',
    'Authenticate Jarvis using the currently configured'
)
content = content.replace(
    'name="Configure Hermes provider"',
    'name="Configure Jarvis provider"'
)
content = content.replace(
    'description=("Open Hermes\\' interactive model/provider setup in a terminal.',
    'description=("Open Jarvis\\' interactive model/provider setup in a terminal.'
)
content = content.replace(
    'when Hermes has not been configured on this machine yet.")',
    'when Jarvis has not been configured on this machine yet.")'
)
content = content.replace(
    '"Return True if Hermes can resolve any runtime provider credentials."',
    '"Return True if Jarvis can resolve any runtime provider credentials."'
)

with open('C:\\Codes\\OpenJarvis\\acp_adapter\\auth.py', 'w') as f:
    f.write(content)

print('Done updating acp_adapter/auth.py')