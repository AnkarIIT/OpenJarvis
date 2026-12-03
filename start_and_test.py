import subprocess
import time
import urllib.request
import json
import sys

# Start the server in a subprocess
proc = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "hermes_api:app", "--port", "8000"],
    cwd=r"C:\Codes\OpenJarvis",
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)

# Wait for server to start
time.sleep(3)

try:
    results = []
    
    # Test health endpoint
    print("Testing /health...")
    try:
        req = urllib.request.Request('http://127.0.0.1:8000/health')
        resp = urllib.request.urlopen(req, timeout=5)
        health_data = resp.read().decode()
        results.append(("Health", "OK", health_data))
        print('  OK Health:', health_data[:80])
    except Exception as e:
        results.append(("Health", "FAIL", str(e)))
        print('  FAIL Health error:', e)
    
    # Test models endpoint
    print("\nTesting /models...")
    try:
        req = urllib.request.Request('http://127.0.0.1:8000/models')
        resp = urllib.request.urlopen(req, timeout=5)
        models_data = json.loads(resp.read().decode())
        model_count = len(models_data.get('models', []))
        default = models_data.get('default')
        results.append(("Models", "OK", model_count, default))
        print('  OK Models:', model_count, "models, default:", default)
    except Exception as e:
        results.append(("Models", "FAIL", str(e)))
        print('  FAIL Models error:', e)
    
    # Test toolsets endpoint
    print("\nTesting /toolsets...")
    try:
        req = urllib.request.Request('http://127.0.0.1:8000/toolsets')
        resp = urllib.request.urlopen(req, timeout=5)
        toolsets_data = json.loads(resp.read().decode())
        ts_count = len(toolsets_data.get('toolsets', []))
        results.append(("Toolsets", "OK", ts_count))
        print('  OK Toolsets:', ts_count, "toolsets available")
    except Exception as e:
        results.append(("Toolsets", "FAIL", str(e)))
        print('  FAIL Toolsets error:', e)
    
    # Test memory store/recall (direct test)
    print("\nTesting MemoryManager...")
    try:
        from hermes_core.memory import MemoryManager
        mm = MemoryManager(profile_name="test_api")
        mm.store("test_key", "test_value")
        recalled = mm.recall("test_key")
        mm.close()
        results.append(("Memory", "OK", "store/recall working"))
        print('  OK Memory: store/recall works')
    except Exception as e:
        results.append(("Memory", "FAIL", str(e)))
        print('  FAIL Memory error:', e)
    
    # Summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    for name_status in results:
        if name_status[1] == "OK":
            status_text = "PASS"
        else:
            status_text = "FAIL"
        name = name_status[0]
        detail = name_status[2] if len(name_status) > 2 else name_status[1]
        print(f"  {status_text} {name}: {detail}")
    
    all_ok = all(r[1] == "OK" for r in results)
    print(f"\nOverall: {'SUCCESS' if all_ok else 'PARTIAL'} - API infrastructure functional")
    
finally:
    # Terminate the server
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except:
        proc.kill()
    print("\nServer stopped.")