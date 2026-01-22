#!/usr/bin/env python3
"""
Startup script for Student Placement System Backend
"""

import os
import sys
import subprocess

def check_requirements():
    """Check if all requirements are installed"""
    try:
        import flask
        import flask_cors
        import flask_bcrypt
        import flask_jwt_extended
        print("✅ All Python dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False



def start_server():
    """Start the Flask development server"""
    print("🚀 Starting Student Placement System Backend...")
    print("📍 API will be available at: http://localhost:5000")
    print("📚 API Documentation: http://localhost:5000/api/docs")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)

    try:
        # Start the Flask app
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")

def main():
    """Main startup function"""
    print("Student Placement System Backend")
    print("=" * 40)

    # Check if we're in the right directory
    if not os.path.exists('app.py'):
        print("❌ Error: app.py not found. Please run this script from the backend directory.")
        sys.exit(1)

    # Check requirements
    if not check_requirements():
        sys.exit(1)

    # Start server
    start_server()

if __name__ == "__main__":
    main()
