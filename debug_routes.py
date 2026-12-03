import sys
sys.path.insert(0, r"C:\Codes\OpenJarvis")

from fastapi import FastAPI
from hermes_core.api_routes import router

app = FastAPI()
app.include_router(router, prefix="/api/v1")

# List ALL routes with full info
print("All routes (with prefix /api/v1):")
for route in app.routes:
    # Get the path and methods
    path = getattr(route, 'path', 'N/A')
    methods = getattr(route, 'methods', 'N/A')
    name = getattr(route, 'name', 'N/A')
    print(f"  path={path}, methods={methods}, name={name}")

# Also check the router's routes directly
print("\nRouter routes (before prefix):")
for route in router.routes:
    path = getattr(route, 'path', 'N/A')
    methods = getattr(route, 'methods', 'N/A')
    name = getattr(route, 'name', 'N/A')
    print(f"  path={path}, methods={methods}, name={name}")