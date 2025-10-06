#!/usr/bin/env python3

"""
Complete Retail AI Web System Launcher
Starts the backend server and opens the web interface
"""

import os
import sys
import time
import webbrowser
import subprocess
import requests
from threading import Thread

def check_dependencies():
    """Check if required packages are installed"""
    required = ['fastapi', 'uvicorn', 'opencv-python', 'ultralytics', 'sqlite3']
    missing = []
    
    for package in required:
        try:
            if package == 'opencv-python':
                import cv2
            elif package == 'sqlite3':
                import sqlite3
            else:
                __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"❌ Missing packages: {', '.join(missing)}")
        print("Install with: pip install " + " ".join(missing))
        return False
    
    return True

def wait_for_server(url, timeout=30):
    """Wait for server to start"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url)
            if response.status_code == 200:
                return True
        except:
            time.sleep(1)
    return False

def start_backend():
    """Start the FastAPI backend server"""
    print("🚀 Starting backend server...")
    try:
        # Start uvicorn server
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", 
            "backend:app", 
            "--host", "0.0.0.0", 
            "--port", "8001",
            "--reload"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        return process
    except Exception as e:
        print(f"❌ Failed to start backend: {e}")
        return None

def main():
    print("🏪 Retail AI Web System")
    print("=" * 50)
    
    # Check dependencies
    print("📦 Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    print("✅ All dependencies available")
    
    # Start backend server
    backend_process = start_backend()
    if not backend_process:
        sys.exit(1)
    
    # Wait for server to start
    print("⏳ Waiting for server to start...")
    server_url = "http://localhost:8001/health"
    
    if wait_for_server(server_url):
        print("✅ Backend server started successfully")
        
        # Open web browser
        web_url = "http://localhost:8001"
        print(f"🌐 Opening web interface: {web_url}")
        
        try:
            webbrowser.open(web_url)
        except:
            print("Could not open browser automatically")
        
        print("\n" + "=" * 50)
        print("🎯 RETAIL AI SYSTEM READY")
        print("=" * 50)
        print(f"📱 Web Interface: {web_url}")
        print("🔧 API Documentation: http://localhost:8001/docs")
        print("📊 System Status: http://localhost:8001/health")
        print("\n🗝️  FEATURES:")
        print("   • Dashboard - Real-time system overview")
        print("   • Camera Zones - Entrance, Shopping, Billing views")
        print("   • Customer Management - Register and track customers")
        print("   • Billing System - Generate bills and process payments")
        print("   • Analytics - Sales and performance metrics")
        print("\n📹 CAMERA ZONES:")
        print("   • ENTRANCE: 1 camera for face registration")
        print("   • SHOPPING: 4 CCTV cameras for item tracking")  
        print("   • BILLING: 2 cameras (face recognition + item detection)")
        print("\n⚙️  ZONE CONTROLS:")
        print("   • Switch zones using navigation tabs")
        print("   • Register customers in entrance zone")
        print("   • Monitor shopping activity across CCTV feeds")
        print("   • Generate bills and process payments in billing zone")
        print("\nPress Ctrl+C to stop the system")
        print("=" * 50)
        
        try:
            # Keep the main thread alive
            backend_process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping system...")
            backend_process.terminate()
            backend_process.wait()
            print("✅ System stopped")
        
    else:
        print("❌ Failed to start server")
        backend_process.terminate()
        sys.exit(1)

if __name__ == "__main__":
    main()