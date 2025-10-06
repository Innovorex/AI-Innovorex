#!/usr/bin/env python3

"""
Startup script for the Zone-Based Retail System
This script starts both the backend API and the retail system
"""

import subprocess
import sys
import time
import os
import threading
import signal
import requests

def start_backend():
    """Start the backend API server"""
    print("Starting backend API server...")
    
    # First try to kill any existing backend processes
    try:
        import psutil
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                cmdline = proc.info['cmdline']
                if cmdline and 'backend.py' in ' '.join(cmdline):
                    print(f"Killing existing backend process: {proc.info['pid']}")
                    proc.kill()
                    time.sleep(1)
            except:
                pass
    except ImportError:
        # psutil not available, try basic approach
        try:
            subprocess.run(['pkill', '-f', 'backend.py'], check=False)
            time.sleep(2)
        except:
            pass
    
    try:
        backend_process = subprocess.Popen([
            sys.executable, "backend.py"
        ], cwd=os.path.dirname(__file__))
        return backend_process
    except Exception as e:
        print(f"Error starting backend: {e}")
        return None

def wait_for_backend(url="http://127.0.0.1:8001", timeout=30):
    """Wait for backend to be ready"""
    print("Waiting for backend to start...")
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            response = requests.get(f"{url}/customers", timeout=1)
            if response.status_code == 200:
                print("✅ Backend is ready!")
                return True
        except:
            pass
        time.sleep(1)
    
    print("❌ Backend failed to start within timeout")
    return False

def start_retail_system(action_model_path=None):
    """Start the retail system"""
    print("Starting zone-based retail system...")
    
    cmd = [sys.executable, "zone_based_retail_system.py"]
    if action_model_path and os.path.exists(action_model_path):
        cmd.extend(["--action_model", action_model_path])
    
    try:
        retail_process = subprocess.Popen(cmd, cwd=os.path.dirname(__file__))
        return retail_process
    except Exception as e:
        print(f"Error starting retail system: {e}")
        return None

def cleanup_processes(*processes):
    """Clean up all processes"""
    print("\nShutting down...")
    for process in processes:
        if process and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()

def main():
    # Check if required files exist
    required_files = [
        "backend.py",
        "zone_based_retail_system.py", 
        "face_recognition_system.py",
        "action_recognition_model.py"
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing required files: {missing_files}")
        return 1
    
    # Check for action model
    action_model_path = "models/best_action_model.pth"
    if not os.path.exists(action_model_path):
        print("⚠️  Action recognition model not found. System will run without action recognition.")
        action_model_path = None
    else:
        print("✅ Action recognition model found")
    
    # Start processes
    backend_process = None
    retail_process = None
    
    try:
        # Start backend
        backend_process = start_backend()
        if not backend_process:
            print("❌ Failed to start backend")
            return 1
        
        # Wait for backend to be ready
        if not wait_for_backend():
            print("❌ Backend not responding")
            return 1
        
        # Start retail system  
        retail_process = start_retail_system(action_model_path)
        if not retail_process:
            print("❌ Failed to start retail system")
            return 1
        
        print("\n" + "="*50)
        print("🚀 Zone-Based Retail System Started Successfully!")
        print("="*50)
        print("\nSystem Information:")
        print(f"  Backend API: http://127.0.0.1:8001")
        print(f"  Action Recognition: {'Enabled' if action_model_path else 'Disabled'}")
        print("\nZone Controls:")
        print("  Press '1' - Entrance Zone (Customer Registration)")
        print("  Press '2' - Shopping Zone (Item Pickup Tracking)")  
        print("  Press '3' - Billing Zone (Item Verification & Payment)")
        print("  Press 'q' - Quit System")
        print("\nThe system is now ready to use!")
        print("="*50)
        
        # Set up signal handler for graceful shutdown
        def signal_handler(signum, frame):
            cleanup_processes(backend_process, retail_process)
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Wait for retail system to finish
        retail_process.wait()
        
    except KeyboardInterrupt:
        print("\nReceived interrupt signal")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cleanup_processes(backend_process, retail_process)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
