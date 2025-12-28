import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath('.'))

# Try to import and run the server
try:
    # Import uvicorn first
    import uvicorn

    # Now try to import the app within a function to delay the import
    def run_server():
        from backend.rag_api import app
        uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)

    if __name__ == "__main__":
        run_server()
except ImportError as e:
    print(f"Import error: {e}")
    print("Trying to install missing dependencies...")

    import subprocess
    import sys

    # Install dependencies
    subprocess.check_call([sys.executable, "-m", "pip", "install", "fastapi==0.104.1", "pydantic==1.10.13", "uvicorn[standard]==0.24.0"])

    # Try again after installation
    import uvicorn

    def run_server():
        from backend.rag_api import app
        uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)

    if __name__ == "__main__":
        run_server()
except Exception as e:
    print(f"Error running server: {e}")
    print("There seems to be a compatibility issue with the FastAPI and Pydantic versions.")
    print("The server cannot be started due to dependency conflicts.")