import sys
sys.path.insert(0, r"C:\Codes\OpenJarvis")

from fastapi import FastAPI
from hermes_core.api_routes import router

app = FastAPI()
app.include_router(router)

# List ALL routes
print("All routes:")
for route in app.routes:
    if hasattr(route, 'methods') and hasattr(route, 'path'):
        print(f"  {route.methods} {route.path}")
    elif hasattr(route, 'path'):
        print(f"  {route.path}")
    elif hasattr(route, 'name'):
        print(f"  {route.name}")