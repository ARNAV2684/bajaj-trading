"""
Trading API Server Runner.

Start the FastAPI server with uvicorn.

Usage:
    python run.py

The server will be available at:
    - API: http://localhost:8000
    - Swagger UI: http://localhost:8000/docs
    - ReDoc: http://localhost:8000/redoc
"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "trading_api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
