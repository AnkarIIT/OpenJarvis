import os

skip = ['.git', '.venv', 'node_modules', '__pycache__', 'website/docs/_static']
files = []
for root, dirs, fnames in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in skip]
    for f in fnames:
        if f.endswith('.py'):
            full = os.path.join(root, f)
            files.append(full)

# Check the nature of hermes references
ref_types = {'logger': 0, 'docstring/comment': 0, 'variable/env': 0, 'other': 0}
ref_files = {}

for f in files:
    try:
        with open(f, 'r', errors='ignore') as fh:
            content = fh.read()
            lower = content.lower()
            if 'hermes' in lower:
                lines = content.split('\n')
                for i, line in enumerate(lines, 1):
                    if 'hermes' in line.lower():
                        key = 'other'
                        if 'getlogger' in line.lower() or 'logger' in line.lower():
                            key = 'logger'
                        elif line.strip().startswith('"""') or line.strip().startswith("'''"):
                            key = 'docstring'
                        elif 'HERMES_' in line.upper() or 'hermes_' in line.lower():
                            key = 'variable/env'

                        if f not in ref_files:
                            ref_files[f] = {'logger': 0, 'docstring': 0, 'variable/env': 0, 'other': 0}
                        ref_files[f][key] += 1
    except:
        pass

# Print summary
logger_count = sum(f.get('logger', 0) for f in ref_files.values())
docstring_count = sum(f.get('docstring', 0) for f in ref_files.values())
var_count = sum(f.get('variable/env', 0) for f in ref_files.values())
other_count = sum(f.get('other', 0) for f in ref_files.values())

print(f'Files with hermes refs: {len(ref_files)}')
print(f'  Logger assignments: {logger_count}')
print(f'  Docstring/comment refs: {docstring_count}')
print(f'  Variable/env references: {var_count}')
print(f'  Other: {other_count}')