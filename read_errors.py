with open('C:\\Codes\\OpenJarvis\\jarvis_state_errors.py', 'r') as f:
    lines = f.readlines()
    for i, line in enumerate(lines[:35], 1):
        print(f"{i}: {line}", end='')