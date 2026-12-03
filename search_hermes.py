import os

skip = ['.git', '.venv', 'node_modules', '__pycache__', 'website/docs/_static']
hermes_files = []

for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in skip]
    for f in files:
        if f.endswith(('.py', '.md', '.yaml', '.yml', '.json', '.toml', '.cfg')):
            full = os.path.join(root, f)
            hermes_files.append(full)

print(f"Total relevant files: {len(hermes_files)}")

# Now search for hermes references
count = 0
for pf in hermes_files:
    try:
        with open(pf, 'r', errors='ignore') as fh:
            content = fh.read()
            if 'hermes' in content.lower():
                count += 1
                if count <= 30:
                    print(f"\n--- {pf} ---")
                    for i, line in enumerate(content.split('\n')[:5], 1):
                        if 'hermes' in line.lower():
                            print(f"  {i}: {line[:100]}")
    except:
        pass

print(f"\nTotal files with 'hermes' reference: {count}")