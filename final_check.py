import os

skip = ['.git', '.venv', 'node_modules', '__pycache__', 'website/docs/_static', 'final_check.py', 'verify_rebrand.py', 'update_loggers.py', 'update_hermes_comments.py', 'update_acp_auth.py']
files = []
for root, dirs, fnames in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in skip]
    for f in fnames:
        if f.endswith('.py'):
            files.append(os.path.join(root, f))

print('=== FINAL REBRAND VERIFICATION ===')
print()

# 1. setup.py
with open('C:\\Codes\\OpenJarvis\\setup.py', 'r') as f:
    s = f.read()
has_jarvis_agent = 'Jarvis Agent' in s
no_hermes_agent = 'Hermes Agent' not in s
has_jarvis_nix = 'JARVIS_NIX_BUILD' in s
no_hermes_agent_script = 'hermes-agent' not in s
print('1. setup.py:')
print('   - Has Jarvis Agent:', has_jarvis_agent)
print('   - No Hermes Agent:', no_hermes_agent)
print('   - Has JARVIS_NIX_BUILD:', has_jarvis_nix)
print('   - No hermes-agent ref:', no_hermes_agent_script)

# 2. pyproject.toml
with open('C:\\Codes\\OpenJarvis\\pyproject.toml', 'r') as f:
    p = f.read()
has_name = 'name = "jarvis-agent"' in p
has_scripts = 'jarvis =' in p and 'jarvis-agent =' in p and 'jarvis-acp =' in p
print()
print('2. pyproject.toml:')
print('   - name = jarvis-agent:', has_name)
print('   - scripts present:', has_scripts)

# 3. Logger check
hermes_logger_count = 0
for f in files:
    try:
        with open(f, 'r', errors='ignore') as fh:
            content = fh.read()
        if 'logger = logging.getLogger("hermes_state")' in content:
            hermes_logger_count += 1
    except:
        pass
print()
print('3. Logger assignments:')
print('   - hermes_state loggers in project:', hermes_logger_count)

# 4. JARVIS_HOME count
jarvis_home_count = 0
for f in files:
    try:
        with open(f, 'r', errors='ignore') as fh:
            jarvis_home_count += fh.read().count('JARVIS_HOME')
    except:
        pass
print()
print('4. JARVIS_HOME references:', jarvis_home_count, 'across', len(files), 'files')

# 5. HERMES_HOME count (backward compat)
hermes_home_count = 0
for f in files:
    try:
        with open(f, 'r', errors='ignore') as fh:
            hermes_home_count += fh.read().count('HERMES_HOME')
    except:
        pass
print('5. HERMES_HOME references:', hermes_home_count, '(backward compat)')

# 6. Backward compat aliases
with open('C:\\Codes\\OpenJarvis\\jarvis_constants.py', 'r') as f:
    c = f.read()
bc_checks = [
    'get_process_hermes_home' in c,
    'get_process_jarvis_home' in c,
    '_get_default_hermes_home' in c,
    '_get_default_jarvis_home' in c,
    'get_hermes_dir' in c,
    'get_jarvis_dir' in c,
    'get_hermes_home' in c,
    'get_jarvis_home' in c,
]
print()
print('6. Backward compat aliases:')
for i, check in enumerate(bc_checks, 1):
    print('   - Alias {}: {}'.format(i, 'PASS' if check else 'FAIL'))

# 7. ACP auth
with open('C:\\Codes\\OpenJarvis\\acp_adapter\\auth.py', 'r') as f:
    a = f.read()
print()
print('7. ACP auth:')
print('   - jarvis-setup:', 'jarvis-setup' in a)
print('   - no hermes-setup:', 'hermes-setup' not in a)

# 8. ACP __init__
with open('C:\\Codes\\OpenJarvis\\acp_adapter\\__init__.py', 'r') as f:
    ai = f.read()
print()
print('8. ACP __init__.py:')
print('   - jarvis-agent:', 'jarvis-agent' in ai)

# 9. state holders
with open('C:\\Codes\\OpenJarvis\\jarvis_state_holders.py', 'r') as f:
    sh = f.read()
print()
print('9. jarvis_state_holders.py:')
print('   - _JARVIS_EXECUTABLES:', '_JARVIS_EXECUTABLES' in sh)
print('   - no _HERMES_EXECUTABLES:', '_HERMES_EXECUTABLES' not in sh)

print()
print('=== VERIFICATION COMPLETE ===')