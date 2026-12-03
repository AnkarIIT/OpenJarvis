import os
import re

skip = ['.git', '.venv', 'node_modules', '__pycache__', 'website/docs/_static']
files = []
for root, dirs, fnames in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in skip]
    for f in fnames:
        if f.startswith('jarvis_state') and f.endswith('.py'):
            full = os.path.join(root, f)
            files.append(full)

updated = 0
for f in files:
    try:
        with open(f, 'r', errors='ignore') as fh:
            content = fh.read()
        if 'hermes_state' in content.lower():
            # Replace hermes_state with jarvis_state in comments/docstrings
            # But be careful not to replace logger names (already updated)
            new_content = re.sub(
                r'hermes_state',
                'jarvis_state',
                content,
                flags=re.IGNORECASE
            )
            if new_content != content:
                with open(f, 'w', encoding='utf-8') as fh:
                    fh.write(new_content)
                updated += 1
    except Exception as e:
        print(f"Error updating {f}: {e}")

print(f"Updated {updated} files with hermes_state -> jarvis_state comments")