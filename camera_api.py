"""
Camera API endpoints for serving live feeds to frontend
Add these endpoints to your backend.py
"""

import cv2
import json
import time
import threading
from typing import Dict, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
import numpy as np
from io import BytesIO

class CameraStreamer:
    def __init__(self, config_file: str = "camera_config.json"):
        self.config_file = config_file
        self.active_cameras = {}
        self.camera_locks = {}
        self.load_camera_config()
    
    def load_camera_config(self):
        """Load camera configuration"""
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            print(f"Warning: {self.config_file} not found. Using default config.")
            self.config = {"camera_setup": {}}
    
    def get_camera_connection(self, camera_config: Dict) -> Optional[cv2.VideoCapture]:
        """Get camera connection based on configuration"""
        connection_type = camera_config.get('connection_type', 'usb')
        
        try:
            if connection_type == 'usb':
                usb_index = camera_config.get('usb_index', 0)
                cap = cv2.VideoCapture(usb_index)
            elif connection_type == 'rtsp':
                rtsp_url = camera_config.get('rtsp_url', '')
                cap = cv2.VideoCapture(rtsp_url)
            else:
                return None
            
            if cap.isOpened():
                # Set camera properties
                resolution = camera_config.get('resolution', [1280, 720])
                fps = camera_config.get('fps', 30)
                
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, resolution[0])
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, resolution[1])
                cap.set(cv2.CAP_PROP_FPS, fps)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce latency
                
                return cap
            else:
                cap.release()
                return None
                
        except Exception as e:
            print(f"Camera connection error: {e}")
            return None
    
    def generate_frame_stream(self, camera_id: str, camera_config: Dict):
        """Generate frames for streaming"""
        cap = self.get_camera_connection(camera_config)
        
        if not cap:
            # Generate error frame
            error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(error_frame, f"Camera {camera_id} Not Available", 
                       (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            _, buffer = cv2.imencode('.jpg', error_frame)
            
            while True:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
                time.sleep(1)
        
        try:
            frame_count = 0
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                frame_count += 1
                
                # Add camera info overlay
                height, width = frame.shape[:2]
                purpose = camera_config.get('purpose', 'monitoring')
                location = camera_config.get('location', 'unknown')
                
                # Add overlay text
                cv2.putText(frame, f"Camera: {camera_id}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f"Location: {location}", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                cv2.putText(frame, f"Purpose: {purpose}", (10, 80), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                cv2.putText(frame, f"Frame: {frame_count}", (10, height-20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                
                # Encode frame
                _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
                
                # Control frame rate
                time.sleep(1/30)  # 30 FPS max
                
        except Exception as e:
            print(f"Frame generation error for {camera_id}: {e}")
        finally:
            if cap:
                cap.release()

# Camera streamer instance
camera_streamer = CameraStreamer()

# Add these endpoints to your backend.py FastAPI app

def add_camera_endpoints(app: FastAPI):
    """Add camera streaming endpoints to FastAPI app"""
    
    @app.get("/camera/entrance/stream")
    async def entrance_camera_stream():
        """Stream entrance camera feed"""
        camera_config = camera_streamer.config.get('camera_setup', {}).get('entrance', {})
        
        if not camera_config.get('enabled', False):
            raise HTTPException(status_code=404, detail="Entrance camera not enabled")
        
        return StreamingResponse(
            camera_streamer.generate_frame_stream("entrance", camera_config),
            media_type="multipart/x-mixed-replace; boundary=frame"
        )
    
    @app.get("/camera/shopping/{camera_num}/stream")
    async def shopping_camera_stream(camera_num: int):
        """Stream shopping zone camera feed"""
        if camera_num < 1 or camera_num > 4:
            raise HTTPException(status_code=400, detail="Camera number must be 1-4")
        
        camera_key = f"camera_{camera_num}"
        camera_config = camera_streamer.config.get('camera_setup', {}).get('shopping', {}).get(camera_key, {})
        
        if not camera_config.get('enabled', False):
            raise HTTPException(status_code=404, detail=f"Shopping camera {camera_num} not enabled")
        
        return StreamingResponse(
            camera_streamer.generate_frame_stream(f"shopping_{camera_num}", camera_config),
            media_type="multipart/x-mixed-replace; boundary=frame"
        )
    
    @app.get("/camera/billing/{camera_type}/stream")
    async def billing_camera_stream(camera_type: str):
        """Stream billing zone camera feed"""
        if camera_type not in ['face', 'item']:
            raise HTTPException(status_code=400, detail="Camera type must be 'face' or 'item'")
        
        camera_key = f"{camera_type}_camera"
        camera_config = camera_streamer.config.get('camera_setup', {}).get('billing', {}).get(camera_key, {})
        
        if not camera_config.get('enabled', False):
            raise HTTPException(status_code=404, detail=f"Billing {camera_type} camera not enabled")
        
        return StreamingResponse(
            camera_streamer.generate_frame_stream(f"billing_{camera_type}", camera_config),
            media_type="multipart/x-mixed-replace; boundary=frame"
        )
    
    @app.get("/camera/status")
    async def camera_status():
        """Get status of all cameras"""
        status = {
            "entrance": {"enabled": False, "connected": False},
            "shopping": {},
            "billing": {}
        }
        
        camera_setup = camera_streamer.config.get('camera_setup', {})
        
        # Check entrance camera
        if 'entrance' in camera_setup:
            config = camera_setup['entrance']
            status['entrance']['enabled'] = config.get('enabled', False)
            if config.get('enabled'):
                cap = camera_streamer.get_camera_connection(config)
                status['entrance']['connected'] = cap is not None
                if cap:
                    cap.release()
        
        # Check shopping cameras
        if 'shopping' in camera_setup:
            for cam_name, config in camera_setup['shopping'].items():
                status['shopping'][cam_name] = {
                    'enabled': config.get('enabled', False),
                    'connected': False,
                    'location': config.get('location', 'unknown')
                }
                if config.get('enabled'):
                    cap = camera_streamer.get_camera_connection(config)
                    status['shopping'][cam_name]['connected'] = cap is not None
                    if cap:
                        cap.release()
        
        # Check billing cameras
        if 'billing' in camera_setup:
            for cam_name, config in camera_setup['billing'].items():
                status['billing'][cam_name] = {
                    'enabled': config.get('enabled', False),
                    'connected': False,
                    'location': config.get('location', 'unknown')
                }
                if config.get('enabled'):
                    cap = camera_streamer.get_camera_connection(config)
                    status['billing'][cam_name]['connected'] = cap is not None
                    if cap:
                        cap.release()
        
        return status

# Usage instructions for adding to backend.py:
"""
To add camera streaming to your backend.py, add these lines:

1. Import the camera API:
from camera_api import add_camera_endpoints

2. After creating your FastAPI app, add:
add_camera_endpoints(app)

3. The following endpoints will be available:
- GET /camera/entrance/stream - Entrance camera feed
- GET /camera/shopping/1/stream - Shopping camera 1 feed
- GET /camera/shopping/2/stream - Shopping camera 2 feed  
- GET /camera/shopping/3/stream - Shopping camera 3 feed
- GET /camera/shopping/4/stream - Shopping camera 4 feed
- GET /camera/billing/face/stream - Billing face camera feed
- GET /camera/billing/item/stream - Billing item camera feed
- GET /camera/status - Status of all cameras

Frontend can use these URLs in <img> tags for live feeds:
<img src="http://localhost:8001/camera/entrance/stream" />
"""