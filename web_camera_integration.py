#!/usr/bin/env python3

"""
Web-integrated Multi-Camera System
Integrates the multi-camera retail system with web frontend
"""

import cv2
import numpy as np
import asyncio
import base64
import json
import time
import threading
from typing import Dict, Optional
from io import BytesIO
from PIL import Image
import requests

class WebCameraStreamer:
    """Streams camera feeds to web frontend"""
    
    def __init__(self, backend_url="http://127.0.0.1:8001"):
        self.backend_url = backend_url
        self.camera_frames = {}
        self.zone_data = {}
        self.running = False
        
        # Create demo frames for each zone
        self.demo_frames = {
            "entrance": self.create_demo_frame("ENTRANCE CAMERA", "Face Registration Active"),
            "shopping_1": self.create_demo_frame("CCTV CAMERA 1", "Shopping Area - Aisle 1"),
            "shopping_2": self.create_demo_frame("CCTV CAMERA 2", "Shopping Area - Aisle 2"), 
            "shopping_3": self.create_demo_frame("CCTV CAMERA 3", "Shopping Area - Checkout"),
            "shopping_4": self.create_demo_frame("CCTV CAMERA 4", "Shopping Area - Exit"),
            "billing_face": self.create_demo_frame("BILLING CAMERA 1", "Face Recognition"),
            "billing_item": self.create_demo_frame("BILLING CAMERA 2", "Item Detection")
        }
        
    def create_demo_frame(self, title, subtitle):
        """Create a demo camera frame"""
        width, height = 640, 480
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Add gradient background
        for y in range(height):
            intensity = int(50 + (y / height) * 100)
            frame[y, :] = [intensity//3, intensity//2, intensity]
        
        # Add camera info
        cv2.putText(frame, title, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(frame, subtitle, (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
        
        # Add timestamp
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, timestamp, (20, height-30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
        
        # Add some detection indicators
        if "ENTRANCE" in title:
            cv2.rectangle(frame, (200, 150), (400, 300), (0, 255, 0), 2)
            cv2.putText(frame, "Face Detection Zone", (210, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        elif "CCTV" in title:
            # Add some item detection boxes
            cv2.rectangle(frame, (100, 200), (180, 280), (255, 0, 0), 2)
            cv2.putText(frame, "Item", (105, 195), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)
            cv2.rectangle(frame, (300, 250), (380, 330), (0, 0, 255), 2)
            cv2.putText(frame, "Person", (305, 245), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
        elif "BILLING" in title:
            if "Face" in subtitle:
                cv2.rectangle(frame, (250, 150), (390, 320), (0, 255, 255), 2)
                cv2.putText(frame, "Customer Face", (255, 145), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            else:
                cv2.rectangle(frame, (200, 300), (280, 380), (255, 255, 0), 2)
                cv2.putText(frame, "Bottle - $2.50", (205, 295), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
        
        return frame
    
    def update_demo_frames(self):
        """Update demo frames with dynamic content"""
        current_time = time.time()
        
        for camera_name, frame in self.demo_frames.items():
            # Update timestamp
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            
            # Clear timestamp area
            cv2.rectangle(frame, (20, 450), (300, 480), (0, 0, 0), -1)
            cv2.putText(frame, timestamp, (20, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
            
            # Add some dynamic elements
            if "entrance" in camera_name:
                # Simulate face detection
                if int(current_time) % 3 == 0:
                    cv2.circle(frame, (300, 225), 5, (0, 255, 0), -1)
                    cv2.putText(frame, "Face Detected", (320, 230), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            elif "shopping" in camera_name:
                # Simulate item tracking
                if int(current_time) % 4 == 0:
                    cv2.circle(frame, (140, 240), 3, (255, 0, 0), -1)
                    cv2.putText(frame, "Item Picked", (150, 245), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)
            
            elif "billing" in camera_name:
                # Simulate billing activity
                if int(current_time) % 2 == 0:
                    if "face" in camera_name:
                        cv2.circle(frame, (320, 235), 4, (0, 255, 255), -1)
                        cv2.putText(frame, "John Doe", (330, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
                    else:
                        cv2.circle(frame, (240, 340), 4, (255, 255, 0), -1)
                        cv2.putText(frame, "Verified", (250, 345), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
    
    def frame_to_base64(self, frame):
        """Convert frame to base64 string for web transmission"""
        _, buffer = cv2.imencode('.jpg', frame)
        frame_base64 = base64.b64encode(buffer).decode('utf-8')
        return f"data:image/jpeg;base64,{frame_base64}"
    
    def start_streaming(self):
        """Start streaming camera feeds"""
        self.running = True
        
        def stream_loop():
            while self.running:
                try:
                    # Update demo frames
                    self.update_demo_frames()
                    
                    # Convert frames to base64
                    frame_data = {}
                    for camera_name, frame in self.demo_frames.items():
                        frame_data[camera_name] = self.frame_to_base64(frame)
                    
                    # Send to web frontend via WebSocket or REST API
                    self.send_frames_to_frontend(frame_data)
                    
                    time.sleep(0.1)  # 10 FPS
                    
                except Exception as e:
                    print(f"Streaming error: {e}")
                    time.sleep(1)
        
        self.stream_thread = threading.Thread(target=stream_loop, daemon=True)
        self.stream_thread.start()
    
    def send_frames_to_frontend(self, frame_data):
        """Send frame data to frontend"""
        try:
            # This would send frames to the web frontend
            # For now, we'll store them for the REST API to serve
            self.camera_frames = frame_data
            
        except Exception as e:
            print(f"Error sending frames to frontend: {e}")
    
    def get_frame(self, camera_name):
        """Get current frame for a camera"""
        return self.camera_frames.get(camera_name)
    
    def stop_streaming(self):
        """Stop streaming"""
        self.running = False

class WebIntegratedRetailSystem:
    """Retail system integrated with web frontend"""
    
    def __init__(self, backend_url="http://127.0.0.1:8001"):
        self.backend_url = backend_url
        self.camera_streamer = WebCameraStreamer(backend_url)
        self.current_zone = "entrance"
        self.customers_detected = 0
        self.items_tracked = 0
        
    def start_system(self):
        """Start the integrated system"""
        print("🚀 Starting Web-Integrated Retail System...")
        
        # Start camera streaming
        self.camera_streamer.start_streaming()
        
        # Start activity simulation
        self.start_activity_simulation()
        
        print("✅ System started - access web interface at http://localhost:8001")
        
    def start_activity_simulation(self):
        """Simulate retail activities for demo"""
        def activity_loop():
            activities = [
                "Customer entered entrance zone",
                "Face registered for new customer", 
                "Customer moved to shopping area",
                "Item picked up: Bottle",
                "Customer at billing counter",
                "Bill generated: $15.50",
                "Payment processed successfully"
            ]
            
            activity_index = 0
            
            while True:
                try:
                    # Send activity to backend
                    activity = activities[activity_index % len(activities)]
                    
                    # Simulate sending activity
                    self.send_activity(activity)
                    
                    activity_index += 1
                    time.sleep(10)  # New activity every 10 seconds
                    
                except Exception as e:
                    print(f"Activity simulation error: {e}")
                    time.sleep(5)
        
        activity_thread = threading.Thread(target=activity_loop, daemon=True)
        activity_thread.start()
    
    def send_activity(self, message):
        """Send activity to backend"""
        try:
            # This would send real activity to the backend
            print(f"📝 Activity: {message}")
            
        except Exception as e:
            print(f"Error sending activity: {e}")
    
    def stop_system(self):
        """Stop the system"""
        self.camera_streamer.stop_streaming()
        print("🛑 System stopped")

def main():
    """Main function to run web-integrated system"""
    print("🏪 Web-Integrated Multi-Camera Retail System")
    print("=" * 60)
    
    # Initialize system
    system = WebIntegratedRetailSystem()
    
    try:
        # Start the system
        system.start_system()
        
        print("\n🎯 SYSTEM READY")
        print("=" * 40)
        print("📱 Open your web browser to: http://localhost:8001")
        print("🎥 Camera feeds are streaming to the web interface")
        print("📊 Real-time data available in dashboard")
        print("\nPress Ctrl+C to stop...")
        
        # Keep running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutting down system...")
        system.stop_system()
        print("✅ System stopped")

if __name__ == "__main__":
    main()