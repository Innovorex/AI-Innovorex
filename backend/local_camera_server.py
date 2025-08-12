#!/usr/bin/env python3
"""
Local Camera Server
Stream local USB camera to remote server for face recognition
Run this on your LOCAL machine with the USB camera
"""

import cv2
import requests
import time
import argparse
import base64
from io import BytesIO
from PIL import Image
import numpy as np

class LocalCameraServer:
    def __init__(self, camera_index=2, remote_server="http://localhost:6005", token=None):
        self.camera_index = camera_index
        self.remote_server = remote_server
        self.token = token
        self.cap = None
        
    def initialize_camera(self):
        """Initialize local camera"""
        print(f"Initializing camera index {self.camera_index}...")
        self.cap = cv2.VideoCapture(self.camera_index)
        
        if not self.cap.isOpened():
            raise Exception(f"Cannot open camera {self.camera_index}")
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        print("✅ Camera initialized successfully!")
        
    def capture_and_send(self):
        """Capture frame and send to remote server for recognition"""
        ret, frame = self.cap.read()
        if not ret:
            print("❌ Failed to capture frame")
            return False
            
        # Convert frame to bytes
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        image_bytes = buffer.tobytes()
        
        # Prepare headers
        headers = {}
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        
        # Send to remote server
        try:
            files = {'file': ('camera_frame.jpg', image_bytes, 'image/jpeg')}
            response = requests.post(
                f"{self.remote_server}/attendance/recognize/",
                headers=headers,
                files=files,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('status') == 'unknown_face':
                    print(f"🔍 Unknown face detected - ID: {result.get('unknown_face_id')}")
                elif 'username' in result:
                    print(f"✅ {result['username']} - {result.get('message', 'Attendance logged')}")
                else:
                    print(f"ℹ️  {result.get('message', 'No face detected')}")
                return True
            else:
                print(f"❌ Server error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def run_continuous(self, interval=2):
        """Run continuous face recognition"""
        print(f"🎥 Starting continuous face recognition (every {interval}s)")
        print("Press Ctrl+C to stop...")
        
        try:
            while True:
                success = self.capture_and_send()
                if not success:
                    print("Retrying in 5 seconds...")
                    time.sleep(5)
                else:
                    time.sleep(interval)
                    
        except KeyboardInterrupt:
            print("\n🛑 Stopping camera server...")
        finally:
            if self.cap:
                self.cap.release()
            print("👋 Camera released. Goodbye!")
    
    def preview_camera(self):
        """Show local camera preview"""
        print("🎥 Camera preview - Press 'q' to quit, 's' to send frame")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            cv2.imshow('Local Camera Preview', frame)
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                break
            elif key == ord('s'):
                print("📸 Sending frame...")
                self.capture_and_send()
        
        cv2.destroyAllWindows()

def main():
    parser = argparse.ArgumentParser(description='Local Camera Server for Remote Face Recognition')
    parser.add_argument('--camera', '-c', type=int, default=2, help='Camera index (default: 2)')
    parser.add_argument('--server', '-s', default='http://localhost:6005', help='Remote server URL')
    parser.add_argument('--token', '-t', help='Authorization token')
    parser.add_argument('--preview', '-p', action='store_true', help='Show camera preview')
    parser.add_argument('--interval', '-i', type=int, default=2, help='Capture interval in seconds')
    
    args = parser.parse_args()
    
    # Login to get token if not provided
    token = args.token
    if not token:
        print("🔐 Getting authorization token...")
        try:
            login_response = requests.post(
                f"{args.server}/users/app_login",
                data={'username': 'hr', 'password': '12345'}
            )
            if login_response.status_code == 200:
                token = login_response.json().get('access_token')
                print("✅ Logged in successfully")
            else:
                print("❌ Login failed - continuing without token")
        except Exception as e:
            print(f"❌ Login error: {e}")
    
    # Initialize camera server
    camera_server = LocalCameraServer(
        camera_index=args.camera,
        remote_server=args.server,
        token=token
    )
    
    try:
        camera_server.initialize_camera()
        
        if args.preview:
            camera_server.preview_camera()
        else:
            camera_server.run_continuous(args.interval)
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()