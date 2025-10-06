#!/usr/bin/env python3

"""
Complete Retail AI System Launcher
Integrates multi-camera system with web frontend
"""

import os
import sys
import time
import webbrowser
import subprocess
import requests
import threading
from pathlib import Path

def print_banner():
    """Print system banner"""
    print("🏪" + "=" * 60 + "🏪")
    print("    RETAIL AI TRACKING SYSTEM - COMPLETE INTEGRATION")
    print("🏪" + "=" * 60 + "🏪")
    print()

def check_system_requirements():
    """Check system requirements and dependencies"""
    print("🔍 Checking System Requirements...")
    print("-" * 40)
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or python_version.minor < 8:
        print("❌ Python 3.8+ required")
        return False
    print(f"✅ Python {python_version.major}.{python_version.minor}")
    
    # Check required packages
    required_packages = {
        'fastapi': 'Web framework',
        'uvicorn': 'ASGI server',
        'opencv-python': 'Computer vision',
        'ultralytics': 'YOLO detection',
        'pillow': 'Image processing',
        'numpy': 'Numerical computing',
        'requests': 'HTTP requests'
    }
    
    missing_packages = []
    for package, description in required_packages.items():
        try:
            if package == 'opencv-python':
                import cv2
            elif package == 'pillow':
                import PIL
            else:
                __import__(package)
            print(f"✅ {package:15} - {description}")
        except ImportError:
            print(f"❌ {package:15} - {description}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n🚨 Missing packages: {', '.join(missing_packages)}")
        print("📦 Install with:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False
    
    print("✅ All dependencies satisfied")
    return True

def check_file_structure():
    """Check if all required files exist"""
    print("\n📁 Checking File Structure...")
    print("-" * 40)
    
    required_files = {
        'backend.py': 'Backend API server',
        'frontend/index.html': 'Web interface',
        'frontend/styles.css': 'Web styling',
        'frontend/app.js': 'Web application logic',
        'web_camera_integration.py': 'Camera integration',
        'multi_camera_retail_system.py': 'Multi-camera system',
        'camera_config.json': 'Camera configuration'
    }
    
    missing_files = []
    for file_path, description in required_files.items():
        if os.path.exists(file_path):
            print(f"✅ {file_path:30} - {description}")
        else:
            print(f"❌ {file_path:30} - {description}")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n🚨 Missing files: {', '.join(missing_files)}")
        return False
    
    print("✅ All required files present")
    return True

def start_backend_server():
    """Start the FastAPI backend server"""
    print("\n🚀 Starting Backend Server...")
    print("-" * 40)
    
    try:
        # Start backend server
        backend_process = subprocess.Popen([
            sys.executable, "-m", "uvicorn",
            "backend:app",
            "--host", "0.0.0.0",
            "--port", "8001",
            "--reload"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        return backend_process
    except Exception as e:
        print(f"❌ Failed to start backend: {e}")
        return None

def wait_for_backend(url="http://localhost:8001/health", timeout=30):
    """Wait for backend to be ready"""
    print("⏳ Waiting for backend to initialize...")
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=2)
            if response.status_code == 200:
                print("✅ Backend server ready")
                return True
        except:
            pass
        
        print("⏳", end="", flush=True)
        time.sleep(1)
    
    print("\n❌ Backend startup timeout")
    return False

def start_camera_system():
    """Start the integrated camera system"""
    print("\n📹 Starting Camera Integration...")
    print("-" * 40)
    
    try:
        # Import and start camera system
        from web_camera_integration import WebIntegratedRetailSystem
        
        camera_system = WebIntegratedRetailSystem()
        camera_system.start_system()
        
        print("✅ Camera system initialized")
        print("📷 Virtual camera feeds active")
        print("🎯 Zone-based processing enabled")
        
        return camera_system
    except Exception as e:
        print(f"❌ Camera system error: {e}")
        return None

def open_web_interface():
    """Open the web interface"""
    print("\n🌐 Opening Web Interface...")
    print("-" * 40)
    
    web_url = "http://localhost:8001"
    
    try:
        webbrowser.open(web_url)
        print(f"✅ Web interface opened: {web_url}")
    except Exception as e:
        print(f"⚠️  Could not open browser automatically: {e}")
        print(f"🔗 Manual URL: {web_url}")

def display_system_info():
    """Display system information and controls"""
    print("\n🎯 SYSTEM READY")
    print("=" * 60)
    
    print("📱 WEB INTERFACE:")
    print("   🔗 Main Dashboard    : http://localhost:8001")
    print("   📚 API Documentation: http://localhost:8001/docs")
    print("   ❤️  System Health    : http://localhost:8001/health")
    
    print("\n📹 CAMERA ZONES:")
    print("   🚪 ENTRANCE (1 cam) : Face registration for new customers")
    print("   🛒 SHOPPING (4 cams): CCTV monitoring for item pickup")
    print("   💳 BILLING  (2 cams): Face recognition + item verification")
    
    print("\n🎮 WEB INTERFACE FEATURES:")
    print("   📊 Dashboard        : Real-time stats and activity feed")
    print("   🎥 Camera Views     : Live feeds from all zones")
    print("   👥 Customer Mgmt    : Register and track customers")
    print("   🧾 Billing System  : Generate bills and process payments")
    print("   📈 Analytics        : Sales metrics and insights")
    
    print("\n🔧 ZONE CONTROLS:")
    print("   • Click zone tabs to switch camera views")
    print("   • Register customers in entrance zone")
    print("   • Monitor shopping activity across CCTV grid")
    print("   • Process billing with dual camera verification")
    
    print("\n⚙️  SYSTEM COMPONENTS:")
    print("   🖥️  Backend API     : FastAPI server on port 8001")
    print("   🌐 Frontend        : Modern web interface")
    print("   📷 Camera System   : Multi-zone virtual feeds")
    print("   💾 Database        : SQLite for customer/billing data")
    
    print("\n💡 TIPS:")
    print("   • System runs without physical cameras using virtual feeds")
    print("   • All data is stored locally in SQLite database")
    print("   • Web interface updates in real-time")
    print("   • Check browser console for debugging")

def monitor_system(backend_process, camera_system):
    """Monitor system health"""
    print("\n⚡ MONITORING SYSTEM HEALTH...")
    print("   Press Ctrl+C to stop the system")
    print("=" * 60)
    
    try:
        while True:
            # Check backend health
            try:
                response = requests.get("http://localhost:8001/health", timeout=2)
                if response.status_code == 200:
                    status = "🟢 ONLINE"
                else:
                    status = "🟡 DEGRADED"
            except:
                status = "🔴 OFFLINE"
            
            # Print periodic status
            current_time = time.strftime("%H:%M:%S")
            print(f"[{current_time}] System Status: {status}", end="", flush=True)
            
            # Check if backend process is still running
            if backend_process.poll() is not None:
                print("\n❌ Backend process stopped unexpectedly")
                break
            
            print("\r", end="")  # Clear line
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutdown signal received...")
        return True
    
    return False

def shutdown_system(backend_process, camera_system):
    """Gracefully shutdown the system"""
    print("\n🛑 SHUTTING DOWN SYSTEM...")
    print("-" * 40)
    
    # Stop camera system
    if camera_system:
        try:
            camera_system.stop_system()
            print("✅ Camera system stopped")
        except Exception as e:
            print(f"⚠️  Camera system shutdown error: {e}")
    
    # Stop backend
    if backend_process:
        try:
            backend_process.terminate()
            backend_process.wait(timeout=10)
            print("✅ Backend server stopped")
        except subprocess.TimeoutExpired:
            print("⚠️  Force killing backend server...")
            backend_process.kill()
        except Exception as e:
            print(f"⚠️  Backend shutdown error: {e}")
    
    print("✅ System shutdown complete")

def main():
    """Main function"""
    print_banner()
    
    # Check system requirements
    if not check_system_requirements():
        print("\n🚨 System requirements not met")
        sys.exit(1)
    
    # Check file structure
    if not check_file_structure():
        print("\n🚨 File structure incomplete")
        sys.exit(1)
    
    # Start backend server
    backend_process = start_backend_server()
    if not backend_process:
        print("\n🚨 Failed to start backend server")
        sys.exit(1)
    
    # Wait for backend to be ready
    if not wait_for_backend():
        print("\n🚨 Backend failed to start properly")
        backend_process.terminate()
        sys.exit(1)
    
    # Start camera system
    camera_system = start_camera_system()
    if not camera_system:
        print("\n⚠️  Camera system failed - continuing with backend only")
    
    # Open web interface
    open_web_interface()
    
    # Display system information
    display_system_info()
    
    # Monitor system
    try:
        user_stopped = monitor_system(backend_process, camera_system)
        
        if user_stopped:
            shutdown_system(backend_process, camera_system)
        else:
            print("\n🚨 System stopped unexpectedly")
            
    except Exception as e:
        print(f"\n🚨 System error: {e}")
        shutdown_system(backend_process, camera_system)
        sys.exit(1)

if __name__ == "__main__":
    main()