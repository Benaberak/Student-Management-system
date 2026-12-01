"""Web Server entry point for the Student Management System.

Serves the REST API and the modern Web UI dashboard with authentication.
"""

from pathlib import Path
import sys
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
STATIC_DIR = PROJECT_ROOT / "static"
DATA_FILE = PROJECT_ROOT / "data" / "students.json"
USERS_FILE = PROJECT_ROOT / "data" / "users.json"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from student_management.storage import JSONStorage
from student_management.manager import StudentManager
from student_management.auth import AuthManager
from student_management.api import create_api_app

# Initialize backend persistence and manager
storage = JSONStorage(DATA_FILE)
manager = StudentManager(storage=storage)
if DATA_FILE.exists():
    try:
        manager.load()
        print(f"[i] Loaded {manager.count()} record(s) from {DATA_FILE.name}")
    except Exception as e:
        print(f"[!] Warning: Could not load initial records: {e}")

# Initialize user accounts and auth manager
user_storage = JSONStorage(USERS_FILE)
auth_manager = AuthManager(storage=user_storage)

# Build FastAPI application
app = create_api_app(manager, auth_manager=auth_manager)

# Serve root index.html
@app.get("/", include_in_schema=False)
def serve_home():
    return FileResponse(STATIC_DIR / "index.html")

# Mount static assets directory
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


def run(host: str = "127.0.0.1", port: int = 8000):
    print("\n" + "=" * 60)
    print("  Student Management System - Web Dashboard (Authenticated)")
    print("=" * 60)
    print(f"  Access UI at:   http://{host}:{port}")
    print(f"  API Docs at:    http://{host}:{port}/docs")
    print("  Default admin:  admin / admin123")
    print("=" * 60 + "\n")
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run()
