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

updated = []
for f in files:
    try:
        with open(f, 'r', errors='ignore') as fh:
            content = fh.read()
        if 'logger = logging.getLogger("hermes_state")' in content:
            new_content = content.replace(
                'logger = logging.getLogger("hermes_state")',
                'logger = logging.getLogger("jarvis_state")'
            )
            if new_content != content:
                with open(f, 'w', encoding='utf-8') as fh:
                    fh.write(new_content)
                updated.append(f)
    except Exception as e:
        print(f"Error updating {f}: {e}")

print(f"Updated {len(updated)} files:")
for f in updated:
    print(f"  {f}")