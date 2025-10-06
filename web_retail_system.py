#!/usr/bin/env python3

import cv2
import numpy as np
from ultralytics import YOLO
import requests
import time
import threading
import json
from datetime import datetime
import sqlite3

# Import from your existing system
from zone_based_retail_system import BillingSystem

class WebRetailSystem:
    """Headless retail system for web interface"""
    
    def __init__(self, backend_url: str = "http://127.0.0.1:8001"):
        print("Initializing Web Retail System...")
        
        # Core components
        self.yolo_model = YOLO('yolov8n.pt')
        self.billing_system = BillingSystem()
        self.backend_url = backend_url
        
        # System state
        self.current_zone = "entrance"
        self.current_frame = None
        self.frame_lock = threading.Lock()
        self.running = False
        
        # Camera setup
        self.camera = None
        self.setup_camera()
        
        print("✅ Web Retail System initialized")
    
    def setup_camera(self):
        """Setup camera or use demo mode"""
        # Try to find a working camera
        for camera_id in range(10):
            try:
                cap = cv2.VideoCapture(camera_id)
                if cap.isOpened():
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        print(f"✅ Camera {camera_id} found")
                        self.camera = cap
                        return
                cap.release()
            except:
                continue
        
        print("No camera found - using demo mode")
        self.camera = None
    
    def create_demo_frame(self, zone: str = None):
        """Create demo frame with zone info"""
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Background
        cv2.rectangle(frame, (0, 0), (640, 100), (52, 73, 94), -1)
        
        # Title
        cv2.putText(frame, "Retail AI System - Web Mode", (20, 40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Zone info
        zone_display = zone or self.current_zone
        zone_color = {"entrance": (255, 0, 0), "shopping": (0, 255, 0), "billing": (0, 0, 255)}
        cv2.putText(frame, f"Zone: {zone_display.upper()}", (20, 80), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, zone_color.get(zone_display, (255, 255, 255)), 2)
        
        # Instructions
        instructions = {
            "entrance": ["Customer Registration Zone", "Face detection and registration"],
            "shopping": ["Shopping Zone", "Item pickup tracking", "Object detection active"],
            "billing": ["Billing Zone", "Item verification", "Bill generation"]
        }
        
        y_offset = 150
        for instruction in instructions.get(zone_display, ["Demo Mode"]):
            cv2.putText(frame, instruction, (50, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += 30
        
        # Add demo objects based on zone
        if zone_display == "shopping":
            # Draw demo detected objects
            cv2.rectangle(frame, (100, 300), (200, 400), (0, 255, 0), 2)
            cv2.putText(frame, "bottle", (105, 295), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            cv2.rectangle(frame, (300, 320), (380, 420), (255, 0, 0), 2)
            cv2.putText(frame, "person", (305, 315), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
        
        return frame
    
    def update_frame(self):
        """Update current frame with processing"""
        if self.camera:
            ret, frame = self.camera.read()
            if ret:
                # Process frame with YOLO
                results = self.yolo_model(frame)
                
                # Draw detections
                for r in results:
                    boxes = r.boxes
                    if boxes is not None:
                        for box in boxes:
                            x1, y1, x2, y2 = map(int, box.xyxy[0])
                            confidence = round(float(box.conf[0]), 2)
                            class_id = int(box.cls[0])
                            class_name = self.yolo_model.names[class_id]
                            
                            # Draw detection
                            color = (0, 255, 0) if class_name == "person" else (255, 0, 0)
                            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                            cv2.putText(frame, f'{class_name} {confidence}', 
                                       (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                # Add zone overlay
                zone_color = {"entrance": (255, 0, 0), "shopping": (0, 255, 0), "billing": (0, 0, 255)}
                cv2.putText(frame, f"Zone: {self.current_zone.upper()}", 
                           (10, frame.shape[0] - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, zone_color[self.current_zone], 2)
                
                with self.frame_lock:
                    self.current_frame = frame
            else:
                # Camera failed, switch to demo
                self.camera = None
        
        if not self.camera:
            # Use demo frame
            with self.frame_lock:
                self.current_frame = self.create_demo_frame(self.current_zone)
    
    def switch_zone(self, zone: str):
        """Switch zones"""
        if zone in ["entrance", "shopping", "billing"]:
            self.current_zone = zone
            print(f"Switched to {zone} zone")
    
    def start_processing(self):
        """Start the processing loop in background"""
        self.running = True
        
        def processing_loop():
            while self.running:
                self.update_frame()
                time.sleep(0.1)  # 10 FPS
        
        self.processing_thread = threading.Thread(target=processing_loop, daemon=True)
        self.processing_thread.start()
        print("✅ Processing started")
    
    def stop_processing(self):
        """Stop processing"""
        self.running = False
        if self.camera:
            self.camera.release()
    
    def get_current_frame(self):
        """Get current processed frame"""
        with self.frame_lock:
            return self.current_frame.copy() if self.current_frame is not None else self.create_demo_frame()

# Global instance
web_system = None

def initialize_web_system():
    """Initialize the web retail system"""
    global web_system
    web_system = WebRetailSystem()
    web_system.start_processing()
    return web_system

def get_web_system():
    """Get or create web system instance"""
    global web_system
    if web_system is None:
        web_system = initialize_web_system()
    return web_system

if __name__ == "__main__":
    system = initialize_web_system()
    
    print("Web Retail System running...")
    print("Open http://127.0.0.1:8001 in your browser")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        system.stop_processing()
        print("System stopped")