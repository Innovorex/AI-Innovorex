#!/usr/bin/env python3
"""
CCTV Camera Setup and Testing for Retail Store
Supports IP cameras, USB cameras, and RTSP streams
"""

import cv2
import json
import time
import threading
import numpy as np
from typing import Dict, List, Optional, Tuple
import requests
import socket

class CameraManager:
    def __init__(self, config_file: str = "camera_config.json"):
        self.config_file = config_file
        self.cameras = {}
        self.active_streams = {}
        self.load_config()
    
    def load_config(self):
        """Load camera configuration from JSON file"""
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
            print("✅ Camera configuration loaded successfully")
        except FileNotFoundError:
            print("❌ Camera config file not found. Creating default configuration...")
            self.create_default_config()
    
    def create_default_config(self):
        """Create default camera configuration for retail store"""
        config = {
            "camera_setup": {
                "entrance": {
                    "camera_id": 0,
                    "rtsp_url": "rtsp://admin:password@192.168.1.101:554/stream1",
                    "http_url": "http://192.168.1.101/mjpeg.cgi",
                    "usb_index": 0,
                    "resolution": [1920, 1080],
                    "fps": 30,
                    "purpose": "face_recognition",
                    "location": "entrance_door",
                    "enabled": True,
                    "connection_type": "usb"  # Change to "rtsp" or "http" for IP cameras
                },
                "shopping": {
                    "camera_1": {
                        "camera_id": 1,
                        "rtsp_url": "rtsp://admin:password@192.168.1.102:554/stream1",
                        "http_url": "http://192.168.1.102/mjpeg.cgi",
                        "usb_index": 1,
                        "resolution": [1920, 1080],
                        "fps": 25,
                        "purpose": "item_tracking",
                        "location": "shopping_area_1",
                        "enabled": True,
                        "connection_type": "usb"
                    },
                    "camera_2": {
                        "camera_id": 2,
                        "rtsp_url": "rtsp://admin:password@192.168.1.103:554/stream1",
                        "http_url": "http://192.168.1.103/mjpeg.cgi",
                        "usb_index": 2,
                        "resolution": [1920, 1080],
                        "fps": 25,
                        "purpose": "item_tracking",
                        "location": "shopping_area_2",
                        "enabled": True,
                        "connection_type": "usb"
                    },
                    "camera_3": {
                        "camera_id": 3,
                        "rtsp_url": "rtsp://admin:password@192.168.1.104:554/stream1",
                        "http_url": "http://192.168.1.104/mjpeg.cgi",
                        "usb_index": 3,
                        "resolution": [1920, 1080],
                        "fps": 25,
                        "purpose": "item_tracking",
                        "location": "shopping_area_3",
                        "enabled": False,  # Enable when camera is available
                        "connection_type": "usb"
                    },
                    "camera_4": {
                        "camera_id": 4,
                        "rtsp_url": "rtsp://admin:password@192.168.1.105:554/stream1",
                        "http_url": "http://192.168.1.105/mjpeg.cgi",
                        "usb_index": 4,
                        "resolution": [1920, 1080],
                        "fps": 25,
                        "purpose": "item_tracking",
                        "location": "shopping_area_4",
                        "enabled": False,  # Enable when camera is available
                        "connection_type": "usb"
                    }
                },
                "billing": {
                    "face_camera": {
                        "camera_id": 5,
                        "rtsp_url": "rtsp://admin:password@192.168.1.106:554/stream1",
                        "http_url": "http://192.168.1.106/mjpeg.cgi",
                        "usb_index": 5,
                        "resolution": [1920, 1080],
                        "fps": 30,
                        "purpose": "face_recognition",
                        "location": "billing_counter_face",
                        "enabled": True,
                        "connection_type": "usb"
                    },
                    "item_camera": {
                        "camera_id": 6,
                        "rtsp_url": "rtsp://admin:password@192.168.1.107:554/stream1",
                        "http_url": "http://192.168.1.107/mjpeg.cgi",
                        "usb_index": 6,
                        "resolution": [1920, 1080],
                        "fps": 25,
                        "purpose": "item_scanning",
                        "location": "billing_counter_items",
                        "enabled": True,
                        "connection_type": "usb"
                    }
                }
            },
            "setup_instructions": {
                "usb_cameras": [
                    "1. Connect USB cameras to available USB ports",
                    "2. Run 'lsusb' to verify camera detection",
                    "3. Test with 'ls /dev/video*' to see video devices",
                    "4. Set connection_type to 'usb' and update usb_index"
                ],
                "ip_cameras": [
                    "1. Connect IP cameras to your network",
                    "2. Find camera IP addresses (check router/DHCP)",
                    "3. Update rtsp_url and http_url with correct IPs",
                    "4. Replace admin:password with camera credentials",
                    "5. Set connection_type to 'rtsp' or 'http'"
                ],
                "common_rtsp_formats": {
                    "hikvision": "rtsp://admin:password@IP:554/Streaming/Channels/101",
                    "dahua": "rtsp://admin:password@IP:554/cam/realmonitor?channel=1&subtype=0",
                    "axis": "rtsp://root:pass@IP/axis-media/media.amp",
                    "generic": "rtsp://username:password@IP:554/stream1"
                }
            }
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        self.config = config
        print(f"✅ Default camera configuration created: {self.config_file}")
        print("📝 Please edit the configuration file with your camera details")
    
    def test_camera_connection(self, camera_config: Dict) -> Tuple[bool, str]:
        """Test connection to a single camera"""
        connection_type = camera_config.get('connection_type', 'usb')
        
        try:
            if connection_type == 'usb':
                return self.test_usb_camera(camera_config)
            elif connection_type == 'rtsp':
                return self.test_rtsp_camera(camera_config)
            elif connection_type == 'http':
                return self.test_http_camera(camera_config)
            else:
                return False, f"Unknown connection type: {connection_type}"
        except Exception as e:
            return False, f"Error testing camera: {str(e)}"
    
    def test_usb_camera(self, camera_config: Dict) -> Tuple[bool, str]:
        """Test USB camera connection"""
        usb_index = camera_config.get('usb_index', 0)
        
        try:
            cap = cv2.VideoCapture(usb_index)
            if not cap.isOpened():
                return False, f"Cannot open USB camera at index {usb_index}"
            
            # Try to read a frame
            ret, frame = cap.read()
            cap.release()
            
            if ret and frame is not None:
                height, width = frame.shape[:2]
                return True, f"USB camera working - Resolution: {width}x{height}"
            else:
                return False, "USB camera opened but cannot read frames"
                
        except Exception as e:
            return False, f"USB camera error: {str(e)}"
    
    def test_rtsp_camera(self, camera_config: Dict) -> Tuple[bool, str]:
        """Test RTSP camera connection"""
        rtsp_url = camera_config.get('rtsp_url', '')
        
        if not rtsp_url:
            return False, "RTSP URL not configured"
        
        try:
            cap = cv2.VideoCapture(rtsp_url)
            if not cap.isOpened():
                return False, f"Cannot connect to RTSP stream: {rtsp_url}"
            
            # Try to read a frame with timeout
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            ret, frame = cap.read()
            cap.release()
            
            if ret and frame is not None:
                height, width = frame.shape[:2]
                return True, f"RTSP camera working - Resolution: {width}x{height}"
            else:
                return False, "RTSP stream connected but cannot read frames"
                
        except Exception as e:
            return False, f"RTSP camera error: {str(e)}"
    
    def test_http_camera(self, camera_config: Dict) -> Tuple[bool, str]:
        """Test HTTP MJPEG camera connection"""
        http_url = camera_config.get('http_url', '')
        
        if not http_url:
            return False, "HTTP URL not configured"
        
        try:
            # Test HTTP connection
            response = requests.get(http_url, timeout=5, stream=True)
            if response.status_code == 200:
                return True, f"HTTP camera accessible at {http_url}"
            else:
                return False, f"HTTP camera returned status {response.status_code}"
                
        except requests.exceptions.RequestException as e:
            return False, f"HTTP camera error: {str(e)}"
    
    def scan_available_cameras(self) -> List[int]:
        """Scan for available USB cameras"""
        available_cameras = []
        
        print("🔍 Scanning for available USB cameras...")
        for i in range(10):  # Check first 10 indices
            try:
                cap = cv2.VideoCapture(i)
                if cap.isOpened():
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        available_cameras.append(i)
                        print(f"✅ Found USB camera at index {i}")
                cap.release()
            except:
                pass
        
        if not available_cameras:
            print("❌ No USB cameras found")
        
        return available_cameras
    
    def test_all_cameras(self) -> Dict:
        """Test all configured cameras"""
        print("🎥 Testing all configured cameras...\n")
        
        results = {}
        camera_setup = self.config.get('camera_setup', {})
        
        # Test entrance camera
        if 'entrance' in camera_setup:
            config = camera_setup['entrance']
            if config.get('enabled', False):
                success, message = self.test_camera_connection(config)
                results['entrance'] = {
                    'success': success,
                    'message': message,
                    'location': config.get('location'),
                    'purpose': config.get('purpose')
                }
                status = "✅" if success else "❌"
                print(f"{status} Entrance Camera: {message}")
            else:
                print("⏸️ Entrance Camera: Disabled in config")
        
        # Test shopping cameras
        if 'shopping' in camera_setup:
            shopping_cameras = camera_setup['shopping']
            for cam_name, config in shopping_cameras.items():
                if config.get('enabled', False):
                    success, message = self.test_camera_connection(config)
                    results[f'shopping_{cam_name}'] = {
                        'success': success,
                        'message': message,
                        'location': config.get('location'),
                        'purpose': config.get('purpose')
                    }
                    status = "✅" if success else "❌"
                    print(f"{status} Shopping {cam_name.title()}: {message}")
                else:
                    print(f"⏸️ Shopping {cam_name.title()}: Disabled in config")
        
        # Test billing cameras
        if 'billing' in camera_setup:
            billing_cameras = camera_setup['billing']
            for cam_name, config in billing_cameras.items():
                if config.get('enabled', False):
                    success, message = self.test_camera_connection(config)
                    results[f'billing_{cam_name}'] = {
                        'success': success,
                        'message': message,
                        'location': config.get('location'),
                        'purpose': config.get('purpose')
                    }
                    status = "✅" if success else "❌"
                    print(f"{status} Billing {cam_name.replace('_', ' ').title()}: {message}")
                else:
                    print(f"⏸️ Billing {cam_name.replace('_', ' ').title()}: Disabled in config")
        
        return results
    
    def start_camera_preview(self, zone: str = "all"):
        """Start live preview of cameras"""
        print(f"🎬 Starting camera preview for {zone}...")
        
        camera_setup = self.config.get('camera_setup', {})
        cameras_to_show = []
        
        if zone == "all" or zone == "entrance":
            if 'entrance' in camera_setup and camera_setup['entrance'].get('enabled'):
                cameras_to_show.append(('Entrance', camera_setup['entrance']))
        
        if zone == "all" or zone == "shopping":
            if 'shopping' in camera_setup:
                for cam_name, config in camera_setup['shopping'].items():
                    if config.get('enabled'):
                        cameras_to_show.append((f'Shopping {cam_name[-1]}', config))
        
        if zone == "all" or zone == "billing":
            if 'billing' in camera_setup:
                for cam_name, config in camera_setup['billing'].items():
                    if config.get('enabled'):
                        cameras_to_show.append((f'Billing {cam_name.replace("_", " ").title()}', config))
        
        if not cameras_to_show:
            print("❌ No enabled cameras found for preview")
            return
        
        # Open camera windows
        active_captures = {}
        
        for name, config in cameras_to_show:
            connection_type = config.get('connection_type', 'usb')
            
            try:
                if connection_type == 'usb':
                    cap = cv2.VideoCapture(config.get('usb_index', 0))
                elif connection_type == 'rtsp':
                    cap = cv2.VideoCapture(config.get('rtsp_url', ''))
                else:
                    continue
                
                if cap.isOpened():
                    active_captures[name] = cap
                    print(f"✅ Opened {name} camera")
                else:
                    print(f"❌ Failed to open {name} camera")
            except Exception as e:
                print(f"❌ Error opening {name}: {e}")
        
        if not active_captures:
            print("❌ No cameras could be opened for preview")
            return
        
        print("\n🎥 Camera preview started. Press 'q' to quit, 's' to save snapshot")
        
        while True:
            try:
                for name, cap in active_captures.items():
                    ret, frame = cap.read()
                    if ret:
                        # Resize frame for display
                        height, width = frame.shape[:2]
                        if width > 640:
                            scale = 640 / width
                            new_width = int(width * scale)
                            new_height = int(height * scale)
                            frame = cv2.resize(frame, (new_width, new_height))
                        
                        # Add camera label
                        cv2.putText(frame, name, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                        cv2.putText(frame, f"Resolution: {width}x{height}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                        
                        cv2.imshow(name, frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    # Save snapshots
                    timestamp = int(time.time())
                    for name, cap in active_captures.items():
                        ret, frame = cap.read()
                        if ret:
                            filename = f"snapshot_{name.replace(' ', '_').lower()}_{timestamp}.jpg"
                            cv2.imwrite(filename, frame)
                            print(f"📸 Saved snapshot: {filename}")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Preview error: {e}")
                break
        
        # Cleanup
        for cap in active_captures.values():
            cap.release()
        cv2.destroyAllWindows()
        print("✅ Camera preview stopped")

def main():
    """Main function to set up and test cameras"""
    print("🏪 Retail Store CCTV Camera Setup")
    print("=" * 50)
    
    camera_manager = CameraManager()
    
    while True:
        print("\nChoose an option:")
        print("1. Scan for available USB cameras")
        print("2. Test all configured cameras")
        print("3. Preview cameras (live view)")
        print("4. Edit camera configuration")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            available = camera_manager.scan_available_cameras()
            if available:
                print(f"\n✅ Found USB cameras at indices: {available}")
                print("💡 Update your camera_config.json with these indices")
            
        elif choice == '2':
            results = camera_manager.test_all_cameras()
            working_cameras = sum(1 for r in results.values() if r['success'])
            total_cameras = len(results)
            print(f"\n📊 Camera Test Summary: {working_cameras}/{total_cameras} cameras working")
            
        elif choice == '3':
            zone_choice = input("Preview which zone? (entrance/shopping/billing/all): ").strip().lower()
            if zone_choice in ['entrance', 'shopping', 'billing', 'all']:
                camera_manager.start_camera_preview(zone_choice)
            else:
                print("❌ Invalid zone choice")
        
        elif choice == '4':
            print(f"\n📝 Edit the configuration file: {camera_manager.config_file}")
            print("💡 Update IP addresses, credentials, and enable/disable cameras as needed")
            
        elif choice == '5':
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please enter 1-5.")

if __name__ == "__main__":
    main()