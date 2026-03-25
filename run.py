"""
Museum API - Main entry point
Run this file to start the server
"""

import uvicorn

if __name__ == "__main__":
    print("🚀 Starting Museum API server...")
    print("📡 Server will be available at: http://localhost:8000")
    print("📚 API documentation at: http://localhost:8000/docs")
    print("-" * 50)
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )