import os

skip = ['.git', '.venv', 'node_modules', '__pycache__', 'website/docs/_static']
files = []
for root, dirs, fnames in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in skip]
    for f in fnames:
        if f.endswith('.py'):
            full = os.path.join(root, f)
            files.append(full)

checks = {}

# 1. Check setup.py has 'Jarvis Agent' not 'Hermes Agent'
with open('C:\\Codes\\OpenJarvis\\setup.py', 'r') as f:
    content = f.read()
checks['setup.py has Jarvis Agent'] = 'Hermes Agent' not in content and 'Jarvis Agent' in content
print(f"1. setup.py: {'PASS' if checks['setup.py has Jarvis Agent'] else 'FAIL'}")

# 2. Check pyproject.toml has jarvis-agent name
with open('C:\\Codes\\OpenJarvis\\pyproject.toml', 'r') as f:
    content = f.read()
checks['pyproject.toml name = jarvis-agent'] = 'name = "jarvis-agent"' in content
print(f"2. pyproject.toml: {'PASS' if checks['pyproject.toml name = jarvis-agent'] else 'FAIL'}")

# 3. Check no hermes_state logger assignments remain
hermes_logger_count = 0
for f in files:
    try:
        with open(f, 'r', errors='ignore') as fh:
            content = fh.read()
        if 'logger = logging.getLogger("hermes_state")' in content:
            hermes_logger_count += 1
    except:
        pass
checks['No hermes_state logger assignments'] = hermes_logger_count == 0
print(f"3. No hermes_state loggers: {'PASS' if checks['No hermes_state logger assignments'] else 'FAIL'} (found {hermes_logger_count})")

# 4. Check JARVIS_HOME references exist
jarvis_home_count = 0
for f in files:
    try:
        with open(f, 'r', errors='ignore') as fh:
            content = fh.read()
        jarvis_home_count += content.count('JARVIS_HOME')
    except:
        pass
checks['JARVIS_HOME references exist'] = jarvis_home_count > 0
print(f"4. JARVIS_HOME refs: {'PASS' if checks['JARVIS_HOME references exist'] else 'FAIL'} (found {jarvis_home_count})")

# 5. Check HERMES_HOME remaining (should be minimal)
hermes_home_count = 0
for f in files:
    try:
        with open(f, 'r', errors='ignore') as fh:
            content = fh.read()
        hermes_home_count += content.count('HERMES_HOME')
    except:
        pass
checks['Minimal HERMES_HOME remaining'] = hermes_home_count < 20
print(f"5. HERMES_HOME minimal: {'PASS' if checks['Minimal HERMES_HOME remaining'] else 'FAIL'} (found {hermes_home_count})")

# 6. Check backward compat aliases in jarvis_constants.py
with open('C:\\Codes\\OpenJarvis\\jarvis_constants.py', 'r') as f:
    content = f.read()
checks['Backward compat aliases exist'] = all([
    'get_process_hermes_home' in content,
    'get_process_jarvis_home' in content,
    '_get_default_hermes_home' in content,
    '_get_default_jarvis_home' in content,
    'get_hermes_dir' in content,
    'get_jarvis_dir' in content,
    'get_hermes_home' in content,
    'get_jarvis_home' in content,
])
print(f"6. Backward compat: {'PASS' if checks['Backward compat aliases exist'] else 'FAIL'}")

# 7. Check acp adapter auth method
with open('C:\\Codes\\OpenJarvis\\acp_adapter\\auth.py', 'r') as f:
    content = f.read()
checks['ACP auth method = jarvis-setup'] = 'jarvis-setup' in content and 'hermes-setup' not in content
print(f"7. ACP auth method: {'PASS' if checks['ACP auth method = jarvis-setup'] else 'FAIL'}")

# 8. Check acp adapter has jarvis-acp references
with open('C:\\Codes\\OpenJarvis\\acp_adapter\\__init__.py', 'r') as f:
    content = f.read()
checks['ACP __init__.py jarvis references'] = 'jarvis-agent' in content
print(f"8. ACP __init__: {'PASS' if checks['ACP __init__.py jarvis references'] else 'FAIL'}")

# 9. Check setup.py scripts include jarvis
checks['setup.py jarvis scripts'] = 'jarvis = ' in content and 'jarvis-agent = ' in content
print(f"9. setup.py scripts: {'PASS' if checks['setup.py jarvis scripts'] else 'FAIL'}")

# 10. Check jarvis_state_holders has new names
with open('C:\\Codes\\OpenJarvis\\jarvis_state_holders.py', 'r') as f:
    content = f.read()
checks['jarvis_state_holders updated'] = '_JARVIS_EXECUTABLES' in content and '_HERMES_EXECUTABLES' not in content
print(f"10. state holders: {'PASS' if checks['jarvis_state_holders updated'] else 'FAIL'}")

# Summary
print('\\n=== REBRAND VERIFICATION SUMMARY ===')
all_pass = all(checks.values())
for k, v in checks.items():
    status = 'PASS' if v else 'FAIL'
    print(f'  {status}: {k}')

print(f'\\nAll checks pass: {all_pass}')