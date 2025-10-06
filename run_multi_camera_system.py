#!/usr/bin/env python3

"""
Multi-Camera Retail System Launcher
Handles zone-based camera configuration and system startup
"""

import sys
import os
import json
import subprocess
import time

def check_dependencies():
    """Check if all required dependencies are available"""
    required_packages = [
        'cv2', 'torch', 'ultralytics', 'requests', 'numpy', 'PIL'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"❌ Missing dependencies: {missing}")
        print("\nTo install missing dependencies:")
        print("pip install opencv-python torch ultralytics requests numpy pillow")
        return False
    
    print("✅ All dependencies available")
    return True

def check_cameras(camera_config):
    """Check which cameras are available"""
    print("\n🔍 Checking camera availability...")
    
    available_cameras = []
    for zone, config in camera_config.items():
        camera_ids = config.get('camera_ids', [])
        zone_cameras = []
        
        for cam_id in camera_ids:
            try:
                import cv2
                cap = cv2.VideoCapture(cam_id)
                if cap.isOpened():
                    ret, frame = cap.read()
                    if ret:
                        available_cameras.append(cam_id)
                        zone_cameras.append(cam_id)
                        print(f"✅ Camera {cam_id} available for {zone}")
                    else:
                        print(f"⚠️  Camera {cam_id} opens but can't read frames ({zone})")
                else:
                    print(f"❌ Camera {cam_id} not available ({zone})")
                cap.release()
            except Exception as e:
                print(f"❌ Error checking camera {cam_id}: {e}")
        
        if not zone_cameras:
            print(f"⚠️  WARNING: No cameras available for {zone} zone")
    
    return available_cameras

def create_minimal_config_for_available_cameras(available_cameras):
    """Create a minimal configuration using only available cameras"""
    config = {
        "entrance": {"camera_ids": [], "purpose": "face_registration"},
        "shopping": {"camera_ids": [], "purpose": "item_tracking"},
        "billing": {"camera_ids": [], "purpose": "billing_verification"}
    }
    
    # Assign cameras based on availability
    if len(available_cameras) >= 1:
        config["entrance"]["camera_ids"] = [available_cameras[0]]
    
    if len(available_cameras) >= 2:
        # Use remaining cameras for shopping (can be multiple)
        if len(available_cameras) >= 4:
            config["shopping"]["camera_ids"] = available_cameras[1:-2]
            config["billing"]["camera_ids"] = available_cameras[-2:]
        elif len(available_cameras) == 3:
            config["shopping"]["camera_ids"] = [available_cameras[1]]
            config["billing"]["camera_ids"] = available_cameras[-2:]
        else:  # exactly 2 cameras
            config["shopping"]["camera_ids"] = [available_cameras[1]]
            config["billing"]["camera_ids"] = [available_cameras[1]]  # Same camera for both
    
    return config

def print_camera_setup(camera_config):
    """Print the camera setup information"""
    print("\n📹 Camera Setup:")
    print("=" * 50)
    
    for zone, config in camera_config.items():
        cameras = config.get('camera_ids', [])
        purpose = config.get('purpose', 'general')
        
        if cameras:
            camera_list = ', '.join(map(str, cameras))
            print(f"{zone.upper():>12} Zone: Camera(s) {camera_list} - {purpose}")
        else:
            print(f"{zone.upper():>12} Zone: No cameras assigned")
    
    print("=" * 50)
    print("\nCamera Zone Functions:")
    print("  ENTRANCE  : Face registration for new customers")
    print("  SHOPPING  : CCTV monitoring for item pickup tracking")  
    print("  BILLING   : Face recognition + item verification")

def start_backend_if_needed():
    """Start the backend server if it's not running"""
    try:
        import requests
        response = requests.get("http://127.0.0.1:8001/health", timeout=2)
        print("✅ Backend server is running")
        return True
    except:
        print("⚠️  Backend server not detected")
        print("Starting backend server...")
        
        try:
            # Try to start the backend
            backend_script = "backend.py"
            if os.path.exists(backend_script):
                subprocess.Popen([sys.executable, backend_script], 
                               stdout=subprocess.DEVNULL, 
                               stderr=subprocess.DEVNULL)
                print("Backend server started")
                time.sleep(3)  # Give it time to start
                return True
            else:
                print(f"❌ Backend script '{backend_script}' not found")
                return False
        except Exception as e:
            print(f"❌ Error starting backend: {e}")
            return False

def main():
    print("🏪 Multi-Camera Retail System Launcher")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Load camera configuration
    config_file = "camera_config.json"
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                camera_config = json.load(f)
            print(f"✅ Loaded camera configuration from {config_file}")
        except Exception as e:
            print(f"❌ Error loading config: {e}")
            sys.exit(1)
    else:
        print(f"❌ Camera configuration file '{config_file}' not found")
        print("Creating default configuration...")
        
        # Create default config
        default_config = {
            "entrance": {"camera_ids": [0], "purpose": "face_registration"},
            "shopping": {"camera_ids": [1, 2], "purpose": "item_tracking"},
            "billing": {"camera_ids": [3, 4], "purpose": "billing_verification"}
        }
        
        try:
            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            camera_config = default_config
            print(f"✅ Default configuration created: {config_file}")
        except Exception as e:
            print(f"❌ Error creating config file: {e}")
            sys.exit(1)
    
    # Check camera availability
    available_cameras = check_cameras(camera_config)
    
    if not available_cameras:
        print("\n❌ No cameras available!")
        print("\nTroubleshooting:")
        print("1. Connect USB cameras")
        print("2. Check camera permissions: sudo chmod 666 /dev/video*")
        print("3. Add user to video group: sudo usermod -a -G video $USER")
        print("4. Restart or run: newgrp video")
        
        choice = input("\nContinue anyway? (y/N): ").lower()
        if choice != 'y':
            sys.exit(1)
    else:
        # Create optimized config for available cameras if needed
        total_configured = sum(len(config.get('camera_ids', [])) for config in camera_config.values())
        if len(available_cameras) < total_configured:
            print(f"\n⚠️  Only {len(available_cameras)} cameras available, but {total_configured} configured")
            print("Creating optimized configuration...")
            camera_config = create_minimal_config_for_available_cameras(available_cameras)
    
    # Print camera setup
    print_camera_setup(camera_config)
    
    # Start backend if needed
    start_backend_if_needed()
    
    print("\n🚀 Starting Multi-Camera Retail System...")
    print("\nSystem Controls:")
    print("  '1' - Switch to Entrance Zone")
    print("  '2' - Switch to Shopping Zone")
    print("  '3' - Switch to Billing Zone")
    print("  'q' - Quit system")
    print("\nPress any key to start...")
    input()
    
    # Start the multi-camera system
    try:
        from multi_camera_retail_system import MultiCameraRetailSystem
        
        # Initialize and run the system
        system = MultiCameraRetailSystem(
            camera_config=camera_config,
            action_model_path='models/best_action_model.pth',
            backend_url='http://127.0.0.1:8001'
        )
        
        system.run()
        
    except KeyboardInterrupt:
        print("\n\n🛑 System stopped by user")
    except Exception as e:
        print(f"\n❌ Error running system: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()