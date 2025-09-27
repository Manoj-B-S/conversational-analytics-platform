#!/usr/bin/env python3
"""
Startup script for the Excel AI Analyzer backend
"""
import uvicorn
import os
import sys

def main():
    """Start the FastAPI server"""
    try:
        # Ensure we're in the right directory
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        
        print("🚀 Starting Excel AI Analyzer Backend...")
        print("📊 Server will be available at: http://localhost:8000")
        print("📚 API documentation at: http://localhost:8000/docs")
        print("🔄 Auto-reload enabled for development")
        print("-" * 50)
        
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()