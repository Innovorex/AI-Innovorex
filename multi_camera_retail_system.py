#!/usr/bin/env python3

import cv2
import torch
import numpy as np
from ultralytics import YOLO
import requests
import time
from collections import deque, defaultdict
import os
import json
from PIL import Image
import torchvision.transforms as transforms
from datetime import datetime
import sqlite3
import threading
from typing import Dict, List, Tuple, Optional

from action_recognition_model import LSTMActionRecognizer, CNN3D

# Try to import face recognition, but make it optional
try:
    from face_recognition_system import FaceRecognizer, PersonTracker
    FACE_RECOGNITION_AVAILABLE = True
except ImportError as e:
    print(f"Face recognition not available: {e}")
    print("System will run without face recognition features")
    FACE_RECOGNITION_AVAILABLE = False
    FaceRecognizer = None
    PersonTracker = None

class CameraManager:
    """Manages multiple cameras for different zones"""
    
    def __init__(self, camera_config: Dict):
        self.camera_config = camera_config
        self.cameras = {}
        self.camera_threads = {}
        self.frames = {}
        self.running = False
        
        self.initialize_cameras()
    
    def initialize_cameras(self):
        """Initialize all cameras based on configuration"""
        for zone, config in self.camera_config.items():
            camera_ids = config.get('camera_ids', [])
            for cam_id in camera_ids:
                try:
                    cap = cv2.VideoCapture(cam_id)
                    if cap.isOpened():
                        ret, frame = cap.read()
                        if ret:
                            self.cameras[f"{zone}_{cam_id}"] = {
                                'cap': cap,
                                'zone': zone,
                                'camera_id': cam_id,
                                'purpose': config.get('purpose', 'general')
                            }
                            self.frames[f"{zone}_{cam_id}"] = frame
                            print(f"✅ Camera {cam_id} initialized for {zone} zone")
                        else:
                            cap.release()
                            print(f"❌ Camera {cam_id} cannot read frames")
                    else:
                        print(f"❌ Cannot open camera {cam_id}")
                except Exception as e:
                    print(f"Error initializing camera {cam_id}: {e}")
    
    def start_capture_threads(self):
        """Start threads to capture frames from all cameras"""
        self.running = True
        for cam_key, cam_info in self.cameras.items():
            thread = threading.Thread(target=self._capture_loop, args=(cam_key,))
            thread.daemon = True
            thread.start()
            self.camera_threads[cam_key] = thread
        print(f"Started capture threads for {len(self.cameras)} cameras")
    
    def _capture_loop(self, cam_key: str):
        """Capture loop for individual camera"""
        cap = self.cameras[cam_key]['cap']
        while self.running:
            ret, frame = cap.read()
            if ret:
                self.frames[cam_key] = frame
            time.sleep(0.01)  # Small delay to prevent excessive CPU usage
    
    def get_frame(self, zone: str, camera_index: int = 0) -> Optional[np.ndarray]:
        """Get frame from specific zone camera"""
        cam_key = f"{zone}_{camera_index}"
        return self.frames.get(cam_key)
    
    def get_all_zone_frames(self, zone: str) -> Dict[str, np.ndarray]:
        """Get all frames from cameras in a specific zone"""
        zone_frames = {}
        for cam_key, frame in self.frames.items():
            if cam_key.startswith(f"{zone}_"):
                zone_frames[cam_key] = frame
        return zone_frames
    
    def stop(self):
        """Stop all camera capture"""
        self.running = False
        for cam_key, cap_info in self.cameras.items():
            cap_info['cap'].release()
        print("All cameras released")

class BillingSystem:
    """Billing system for generating customer bills"""
    
    def __init__(self, database_path: str = "retail_tracking.db"):
        self.database_path = database_path
        self.init_billing_database()
    
    def init_billing_database(self):
        """Initialize billing database tables"""
        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        
        # Create bills table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bills (
                bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_id INTEGER NOT NULL,
                person_name TEXT,
                bill_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_amount REAL DEFAULT 0.0,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY (person_id) REFERENCES customers (person_id)
            )
        """)
        
        # Create bill_items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bill_items (
                bill_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                bill_id INTEGER NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                FOREIGN KEY (bill_id) REFERENCES bills (bill_id)
            )
        """)
        
        # Create item_prices table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS item_prices (
                item_name TEXT PRIMARY KEY,
                price REAL NOT NULL,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Insert default prices
        default_prices = {
            "bottle": 2.50,
            "cup": 1.99,
            "bowl": 3.99,
            "banana": 0.99,
            "apple": 1.50,
            "orange": 1.25,
            "item": 1.00  # default price
        }
        
        for item, price in default_prices.items():
            cursor.execute("""
                INSERT OR IGNORE INTO item_prices (item_name, price) 
                VALUES (?, ?)
            """, (item, price))
        
        conn.commit()
        conn.close()
    
    def get_item_price(self, item_name: str) -> float:
        """Get price for an item"""
        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT price FROM item_prices WHERE item_name = ?", (item_name,))
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else 1.00  # Default price
    
    def generate_bill(self, person_id: int, person_name: str = None) -> dict:
        """Generate bill for a customer"""
        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        
        # Get customer's cart
        cursor.execute("SELECT item_name, quantity FROM carts WHERE person_id = ?", (person_id,))
        cart_items = cursor.fetchall()
        
        if not cart_items:
            conn.close()
            return {"error": "No items in cart", "bill_id": None}
        
        # Create bill
        cursor.execute("""
            INSERT INTO bills (person_id, person_name, status) 
            VALUES (?, ?, 'pending')
        """, (person_id, person_name))
        
        bill_id = cursor.lastrowid
        total_amount = 0.0
        
        # Add bill items
        bill_items = []
        for item_name, quantity in cart_items:
            unit_price = self.get_item_price(item_name)
            total_price = unit_price * quantity
            total_amount += total_price
            
            cursor.execute("""
                INSERT INTO bill_items (bill_id, item_name, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?)
            """, (bill_id, item_name, quantity, unit_price, total_price))
            
            bill_items.append({
                "item_name": item_name,
                "quantity": quantity,
                "unit_price": unit_price,
                "total_price": total_price
            })
        
        # Update bill total
        cursor.execute("UPDATE bills SET total_amount = ? WHERE bill_id = ?", (total_amount, bill_id))
        
        conn.commit()
        conn.close()
        
        return {
            "bill_id": bill_id,
            "person_id": person_id,
            "person_name": person_name,
            "items": bill_items,
            "total_amount": total_amount,
            "timestamp": datetime.now().isoformat()
        }
    
    def finalize_bill(self, bill_id: int) -> bool:
        """Finalize a bill and clear customer's cart"""
        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        
        # Get bill info
        cursor.execute("SELECT person_id FROM bills WHERE bill_id = ?", (bill_id,))
        result = cursor.fetchone()
        
        if not result:
            conn.close()
            return False
        
        person_id = result[0]
        
        # Update bill status
        cursor.execute("UPDATE bills SET status = 'paid' WHERE bill_id = ?", (bill_id,))
        
        # Clear customer's cart
        cursor.execute("DELETE FROM carts WHERE person_id = ?", (person_id,))
        
        conn.commit()
        conn.close()
        
        return True

class MultiCameraRetailSystem:
    """Multi-camera retail system with zone-specific camera assignments"""
    
    def __init__(self, camera_config: Dict, action_model_path: str = None, backend_url: str = "http://127.0.0.1:8001"):
        # Initialize camera manager
        self.camera_manager = CameraManager(camera_config)
        
        # System components
        self.yolo_model = YOLO('yolov8n.pt')
        
        # Initialize face recognition if available
        if FACE_RECOGNITION_AVAILABLE:
            self.face_recognizer = FaceRecognizer()
            self.person_tracker = PersonTracker(self.face_recognizer)
            print("Face recognition system initialized")
        else:
            self.face_recognizer = None
            self.person_tracker = None
            print("Running without face recognition")
            
        self.billing_system = BillingSystem()
        
        # Action recognition (optional)
        self.action_recognizer = None
        if action_model_path and os.path.exists(action_model_path):
            try:
                self.action_recognizer = ActionRecognitionInference(action_model_path)
                print("Action recognition model loaded successfully")
            except Exception as e:
                print(f"Could not load action model: {e}")
        
        # Backend communication
        self.backend_url = backend_url
        
        # Zone system
        self.current_zone = "entrance"  # entrance, shopping, billing
        self.zone_history = []
        
        # Customer tracking
        self.registered_customers = {}  # person_id -> customer_info
        self.active_customers = {}  # Currently in shop
        
        # Shopping tracking
        self.person_tracks = {}
        self.person_action_states = {}
        self.person_cooldowns = {}
        self.action_confidence_threshold = 0.6
        self.cooldown_time = 2.0
        
        # Billing state
        self.current_bill = None
        self.billing_customer = None
        self.verified_items = set()
        
        # UI state
        self.show_instructions = True
        self.registration_mode = False
        self.registration_name = ""
        self.waiting_for_name = False
        
        # Multi-camera display state
        self.display_mode = "single"  # single, split, grid
        
        print(f"Multi-Camera Retail System initialized")
    
    def switch_zone(self, zone: str):
        """Switch between different zones"""
        if zone in ["entrance", "shopping", "billing"]:
            self.zone_history.append(self.current_zone)
            self.current_zone = zone
            print(f"Switched to {zone} zone")
            
            # Reset zone-specific state
            if zone == "entrance":
                self.registration_mode = False
                self.registration_name = ""
            elif zone == "billing":
                self.current_bill = None
                self.billing_customer = None
                self.verified_items = set()
    
    def process_entrance_zone(self) -> Dict[str, np.ndarray]:
        """Process entrance zone - customer registration (single camera)"""
        processed_frames = {}
        
        # Get entrance camera frame
        entrance_frame = self.camera_manager.get_frame("entrance", 0)
        if entrance_frame is None:
            return processed_frames
        
        frame = entrance_frame.copy()
        recognition_results = []
        
        # Only process if face recognition is available
        if self.face_recognizer:
            # For registration, use face detection (works with empty database)
            if self.registration_mode:
                recognition_results = self.face_recognizer.detect_faces_only(frame)
            else:
                # For normal recognition, use the full recognition system
                recognition_results = self.face_recognizer.recognize_faces(frame)
            
            frame = self.face_recognizer.draw_face_recognition_results(frame, recognition_results)
        else:
            # Show message that face recognition is not available
            cv2.putText(frame, "Face recognition not available", (10, frame.shape[0] - 120), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Show registration status
        if self.registration_mode:
            status_text = f"REGISTRATION MODE: {self.registration_name}"
            cv2.putText(frame, status_text, (10, frame.shape[0] - 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            face_count_text = f"Faces detected: {len(recognition_results)}"
            cv2.putText(frame, face_count_text, (10, frame.shape[0] - 75), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Handle registration
        if self.registration_mode and recognition_results:
            # Use any face for registration (prefer unknown)
            unknown_faces = [r for r in recognition_results if r['name'] == 'Unknown']
            face_to_use = unknown_faces[0] if unknown_faces else recognition_results[0]
            
            top, right, bottom, left = face_to_use['location']
            
            # Draw registration prompt
            cv2.rectangle(frame, (left, top-60), (right, top), (0, 255, 255), cv2.FILLED)
            cv2.putText(frame, f"Registering: {self.registration_name}", 
                       (left, top-40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
            cv2.putText(frame, "Press ENTER to confirm", 
                       (left, top-20), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
        elif self.registration_mode:
            # No faces detected - show help
            help_text = "No faces detected - improve lighting or move closer"
            cv2.putText(frame, help_text, (10, frame.shape[0] - 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        # Display instructions
        if self.show_instructions:
            if self.waiting_for_name:
                instructions = [
                    "ENTRANCE ZONE - Customer Registration (Camera 1)",
                    ">> Enter name in TERMINAL, then press SPACEBAR here <<",
                    "Press '2' to switch to Shopping Zone",
                    "Press '3' to switch to Billing Zone"
                ]
            elif self.registration_mode:
                instructions = [
                    "ENTRANCE ZONE - Customer Registration (Camera 1)",
                    f">> Registering: {self.registration_name} <<",
                    "Position face clearly and press ENTER to register",
                    "Press 'r' to cancel and start over"
                ]
            else:
                instructions = [
                    "ENTRANCE ZONE - Customer Registration (Camera 1)",
                    "Press 'r' to register new customer",
                    "Press '2' to switch to Shopping Zone",
                    "Press '3' to switch to Billing Zone"
                ]
            
            y_offset = 30
            for instruction in instructions:
                cv2.putText(frame, instruction, (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                y_offset += 25
        
        # Store recognition results for other methods
        self._last_recognition_results = recognition_results
        
        processed_frames["entrance_0"] = frame
        return processed_frames
    
    def process_shopping_zone(self) -> Dict[str, np.ndarray]:
        """Process shopping zone - CCTV cameras for item tracking"""
        processed_frames = {}
        current_time = time.time()
        
        # Get all CCTV camera frames for shopping zone
        shopping_frames = self.camera_manager.get_all_zone_frames("shopping")
        
        if not shopping_frames:
            return processed_frames
        
        # Process each CCTV camera
        for cam_key, frame in shopping_frames.items():
            processed_frame = frame.copy()
            
            # YOLO detection and tracking
            results = self.yolo_model.track(processed_frame, persist=True, tracker="bytetrack.yaml", stream=True)
            
            current_persons = {}
            current_items = {}
            item_bboxes = []
            
            # Process detections
            for r in results:
                boxes = r.boxes
                if boxes.id is not None:
                    for i, box in enumerate(boxes):
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        confidence = round(float(box.conf[0]), 2)
                        class_id = int(box.cls[0])
                        track_id = int(boxes.id[i])
                        class_name = self.yolo_model.names[class_id]
                        
                        bbox = (x1, y1, x2, y2)
                        
                        if class_name == "person":
                            current_persons[track_id] = {
                                "bbox": bbox,
                                "confidence": confidence,
                                "last_seen": current_time
                            }
                        elif class_name in ["bottle", "cup", "bowl", "banana", "apple", "orange"]:
                            current_items[track_id] = {
                                "bbox": bbox,
                                "class_name": class_name,
                                "confidence": confidence,
                                "last_seen": current_time
                            }
                            item_bboxes.append(bbox)
                        
                        # Draw detection
                        color = (0, 255, 0) if class_name == "person" else (255, 0, 0)
                        
                        if class_name == "person":
                            person_name = self.person_tracker.get_person_name(track_id) if self.person_tracker else f"Person_{track_id}"
                            label = f'{person_name} ID:{track_id}'
                        else:
                            label = f'{class_name} ID:{track_id}'
                        
                        cv2.rectangle(processed_frame, (x1, y1), (x2, y2), color, 2)
                        cv2.putText(processed_frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            # Action recognition or basic tracking (only on primary camera)
            if cam_key.endswith("_0"):  # Primary shopping camera
                if self.action_recognizer:
                    self.process_action_recognition(processed_frame, current_persons, item_bboxes, current_time)
                else:
                    self.process_basic_item_tracking(current_persons, current_items, current_time)
                
                # Update tracking state
                self.person_tracks = current_persons
            
            # Display camera info
            camera_id = cam_key.split('_')[1]
            cv2.putText(processed_frame, f"CCTV Camera {camera_id}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            
            # Display instructions (only on primary camera)
            if cam_key.endswith("_0") and self.show_instructions:
                instructions = [
                    f"SHOPPING ZONE - CCTV Tracking ({len(shopping_frames)} cameras)",
                    f"Tracking {len(current_persons)} customers, {len(current_items)} items",
                    "Customers pick items automatically tracked",
                    "Press '3' for Billing Zone, '1' for Entrance Zone"
                ]
                
                y_offset = 60
                for instruction in instructions:
                    cv2.putText(processed_frame, instruction, (10, y_offset), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    y_offset += 25
            
            processed_frames[cam_key] = processed_frame
        
        return processed_frames
    
    def process_billing_zone(self) -> Dict[str, np.ndarray]:
        """Process billing zone - two cameras (face recognition + item detection)"""
        processed_frames = {}
        
        # Get billing camera frames
        billing_frames = self.camera_manager.get_all_zone_frames("billing")
        
        if not billing_frames:
            return processed_frames
        
        # Process face recognition camera (camera 0)
        face_cam_key = "billing_0"
        if face_cam_key in billing_frames:
            face_frame = billing_frames[face_cam_key].copy()
            
            # Face recognition for customer identification
            if self.face_recognizer:
                recognition_results = self.face_recognizer.recognize_faces(face_frame)
                face_frame = self.face_recognizer.draw_face_recognition_results(face_frame, recognition_results)
                self._last_recognition_results = recognition_results
            
            cv2.putText(face_frame, "Face Recognition Camera", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            processed_frames[face_cam_key] = face_frame
        
        # Process item detection camera (camera 1)
        item_cam_key = "billing_1"
        if item_cam_key in billing_frames:
            item_frame = billing_frames[item_cam_key].copy()
            
            # Item detection for verification
            results = self.yolo_model(item_frame, stream=True)
            
            detected_items = []
            for r in results:
                boxes = r.boxes
                if boxes is not None:
                    for box in boxes:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        confidence = round(float(box.conf[0]), 2)
                        class_id = int(box.cls[0])
                        class_name = self.yolo_model.names[class_id]
                        
                        if class_name in ["bottle", "cup", "bowl", "banana", "apple", "orange"] and confidence > 0.5:
                            detected_items.append(class_name)
                            
                            # Draw detection
                            color = (0, 255, 0) if class_name in self.verified_items else (255, 0, 0)
                            cv2.rectangle(item_frame, (x1, y1), (x2, y2), color, 2)
                            
                            status = "✓ Verified" if class_name in self.verified_items else "○ Show item"
                            cv2.putText(item_frame, f'{class_name} - {status}', 
                                       (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            # Auto-verify detected items
            for item in detected_items:
                self.verified_items.add(item)
            
            cv2.putText(item_frame, "Item Detection Camera", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)
            
            processed_frames[item_cam_key] = item_frame
        
        # Display current bill on face camera if exists
        if self.current_bill and face_cam_key in processed_frames:
            self.display_bill_on_frame(processed_frames[face_cam_key], self.current_bill)
        
        # Display instructions on face camera
        if self.show_instructions and face_cam_key in processed_frames:
            instructions = [
                "BILLING ZONE - Dual Camera System",
                f"Items verified: {len(self.verified_items)}",
                "Press 'b' to generate bill for customer",
                "Press 'p' to process payment",
                "Show items to Item Camera (right) for verification"
            ]
            
            frame_height = processed_frames[face_cam_key].shape[0]
            y_offset = frame_height - 150
            for instruction in instructions:
                cv2.putText(processed_frames[face_cam_key], instruction, (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                y_offset += 25
        
        return processed_frames
    
    def display_bill_on_frame(self, frame: np.ndarray, bill: dict):
        """Display bill information on frame"""
        # Bill background
        overlay = frame.copy()
        cv2.rectangle(overlay, (frame.shape[1] - 400, 50), (frame.shape[1] - 10, 400), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Bill content
        y_offset = 80
        cv2.putText(frame, "BILL", (frame.shape[1] - 380, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        y_offset += 40
        
        customer_display = bill['person_name'] or f"Person {bill['person_id']}"
        cv2.putText(frame, f"Customer: {customer_display}", 
                   (frame.shape[1] - 380, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        y_offset += 25
        
        cv2.putText(frame, f"Bill ID: {bill['bill_id']}", 
                   (frame.shape[1] - 380, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        y_offset += 35
        
        # Items
        for item in bill['items']:
            item_text = f"{item['item_name']} x{item['quantity']} = ${item['total_price']:.2f}"
            cv2.putText(frame, item_text, (frame.shape[1] - 380, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
            y_offset += 20
        
        y_offset += 15
        cv2.putText(frame, f"TOTAL: ${bill['total_amount']:.2f}", 
                   (frame.shape[1] - 380, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    
    def create_combined_display(self, zone_frames: Dict[str, np.ndarray]) -> np.ndarray:
        """Create combined display for multiple cameras"""
        if not zone_frames:
            return np.zeros((480, 640, 3), dtype=np.uint8)
        
        frame_list = list(zone_frames.values())
        
        if len(frame_list) == 1:
            return frame_list[0]
        elif len(frame_list) == 2:
            # Side by side
            frame1, frame2 = frame_list[0], frame_list[1]
            h1, w1 = frame1.shape[:2]
            h2, w2 = frame2.shape[:2]
            
            # Resize to same height
            target_height = min(h1, h2)
            frame1_resized = cv2.resize(frame1, (int(w1 * target_height / h1), target_height))
            frame2_resized = cv2.resize(frame2, (int(w2 * target_height / h2), target_height))
            
            return np.hstack([frame1_resized, frame2_resized])
        else:
            # Grid layout for multiple cameras
            rows = int(np.ceil(np.sqrt(len(frame_list))))
            cols = int(np.ceil(len(frame_list) / rows))
            
            # Resize all frames to same size
            target_size = (320, 240)
            resized_frames = [cv2.resize(frame, target_size) for frame in frame_list]
            
            # Create grid
            grid_rows = []
            for row in range(rows):
                row_frames = []
                for col in range(cols):
                    idx = row * cols + col
                    if idx < len(resized_frames):
                        row_frames.append(resized_frames[idx])
                    else:
                        row_frames.append(np.zeros((*target_size[::-1], 3), dtype=np.uint8))
                
                if row_frames:
                    grid_rows.append(np.hstack(row_frames))
            
            return np.vstack(grid_rows) if grid_rows else np.zeros((480, 640, 3), dtype=np.uint8)
    
    def send_item_event(self, person_id: int, item_name: str, action: str):
        """Send item event to backend API"""
        try:
            person_name = self.person_tracker.get_person_name(person_id) if self.person_tracker else f"Person_{person_id}"
            
            response = requests.post(f"{self.backend_url}/event/item", json={
                "person_id": person_id,
                "person_name": person_name,
                "item_name": item_name,
                "action": action
            })
            response.raise_for_status()
            print(f"✅ Event sent: {person_name} {action} {item_name}")
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Error sending event to backend: {e}")
            return False
    
    def register_customer_at_entrance(self, frame: np.ndarray, person_id: int, face_location: tuple):
        """Register customer when entering the shop"""
        if not self.registration_name.strip():
            print("No name provided for registration")
            return False
        
        # Register face
        if self.face_recognizer and self.face_recognizer.register_new_face(frame, self.registration_name, face_location):
            # Add to registered customers
            self.registered_customers[person_id] = {
                "name": self.registration_name,
                "entry_time": time.time(),
                "status": "entered"
            }
            
            self.active_customers[person_id] = self.registered_customers[person_id].copy()
            
            print(f"✅ Customer {self.registration_name} registered and entered the shop")
            
            # Reset registration state
            self.registration_mode = False
            self.registration_name = ""
            return True
        
        return False
    
    def process_action_recognition(self, frame: np.ndarray, current_persons: dict, 
                                 item_bboxes: list, current_time: float):
        """Process with action recognition"""
        # Add frame to action recognizer buffer
        processed_frame = self.action_recognizer.preprocess_frame(frame)
        self.action_recognizer.frame_buffer.append(processed_frame)
        
        if len(self.action_recognizer.frame_buffer) >= self.action_recognizer.sequence_length:
            raw_action, raw_confidence = self.action_recognizer.predict_action()
            action, confidence = self.action_recognizer.smooth_predictions(raw_action, raw_confidence)
            
            # Display action
            action_text = f"Action: {action} ({confidence:.2f})"
            cv2.putText(frame, action_text, (10, frame.shape[0] - 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            # Process action if confident
            if confidence > self.action_confidence_threshold and action != "none":
                self.process_detected_action(action, current_persons, item_bboxes, current_time)
    
    def process_detected_action(self, action: str, current_persons: dict, 
                               item_bboxes: list, current_time: float):
        """Process detected pickup/putback action"""
        if not current_persons or not item_bboxes:
            return
        
        # Find person closest to items
        best_person_id = None
        min_distance = float('inf')
        
        for person_id, person_info in current_persons.items():
            # Check cooldown
            if person_id in self.person_cooldowns:
                if current_time - self.person_cooldowns[person_id] < self.cooldown_time:
                    continue
            
            # Check proximity to items
            person_bbox = person_info["bbox"]
            px1, py1, px2, py2 = person_bbox
            person_center = ((px1 + px2) // 2, (py1 + py2) // 2)
            
            for item_bbox in item_bboxes:
                ix1, iy1, ix2, iy2 = item_bbox
                item_center = ((ix1 + ix2) // 2, (iy1 + iy2) // 2)
                distance = np.sqrt((person_center[0] - item_center[0])**2 + 
                                 (person_center[1] - item_center[1])**2)
                
                if distance < 100 and distance < min_distance:
                    min_distance = distance
                    best_person_id = person_id
        
        # Send event for the best person
        if best_person_id is not None:
            backend_action = "picked" if action == "picking_up" else "put_back"
            
            if self.send_item_event(best_person_id, "item", backend_action):
                self.person_cooldowns[best_person_id] = current_time
    
    def process_basic_item_tracking(self, current_persons: dict, current_items: dict, current_time: float):
        """Basic item tracking without action recognition"""
        # Simple proximity-based tracking (simplified version)
        pass
    
    def generate_customer_bill(self) -> dict:
        """Generate bill for customer in billing zone"""
        # Get recognized customer from current frame
        recognition_results = getattr(self, '_last_recognition_results', [])
        stable_recognitions = [r for r in recognition_results if r.get('stable', False)]
        
        if not stable_recognitions:
            return {"error": "No customer recognized"}
        
        customer_name = stable_recognitions[0]['name']
        
        # Find customer in database by name
        try:
            response = requests.get(f"{self.backend_url}/customers")
            response.raise_for_status()
            customers = response.json()
            
            customer = None
            for c in customers:
                if c['person_name'] == customer_name:
                    customer = c
                    break
            
            if not customer:
                return {"error": f"Customer {customer_name} not found in system"}
            
            person_id = customer['person_id']
            
            # Generate bill
            bill = self.billing_system.generate_bill(person_id, customer_name)
            
            if 'error' not in bill:
                self.current_bill = bill
                self.billing_customer = customer
                print(f"✅ Bill generated for {customer_name}: ${bill['total_amount']:.2f}")
            
            return bill
            
        except Exception as e:
            return {"error": f"Error generating bill: {e}"}
    
    def finalize_payment(self) -> bool:
        """Finalize payment and clear cart"""
        if not self.current_bill:
            print("No active bill to finalize")
            return False
        
        bill_id = self.current_bill['bill_id']
        
        if self.billing_system.finalize_bill(bill_id):
            customer_name = self.current_bill['person_name']
            total = self.current_bill['total_amount']
            
            print(f"✅ Payment processed for {customer_name}: ${total:.2f}")
            print("Cart cleared, customer can exit")
            
            # Reset billing state
            self.current_bill = None
            self.billing_customer = None
            self.verified_items.clear()
            
            return True
        
        return False
    
    def run(self):
        """Main system loop"""
        # Start camera capture threads
        self.camera_manager.start_capture_threads()
        
        print("Multi-Camera Retail System Started")
        print("\nGeneral Controls:")
        print("  '1' - Entrance Zone")
        print("  '2' - Shopping Zone") 
        print("  '3' - Billing Zone")
        print("  'i' - Toggle instructions")
        print("  'd' - Debug face database")
        print("  'v' - Cycle display mode")
        print("  'q' - Quit")
        print("\nZone-specific controls shown on screen")
        
        try:
            while True:
                # Process current zone
                if self.current_zone == "entrance":
                    zone_frames = self.process_entrance_zone()
                elif self.current_zone == "shopping":
                    zone_frames = self.process_shopping_zone()
                elif self.current_zone == "billing":
                    zone_frames = self.process_billing_zone()
                else:
                    zone_frames = {}
                
                # Create combined display
                display_frame = self.create_combined_display(zone_frames)
                
                # Display zone info
                zone_color = {"entrance": (255, 0, 0), "shopping": (0, 255, 0), "billing": (0, 0, 255)}
                cv2.putText(display_frame, f"Zone: {self.current_zone.upper()}", 
                           (10, display_frame.shape[0] - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, zone_color[self.current_zone], 2)
                
                cv2.imshow('Multi-Camera Retail System', display_frame)
                
                key = cv2.waitKey(1) & 0xFF
                
                # General controls
                if key == ord('q'):
                    break
                elif key == ord('1'):
                    self.switch_zone("entrance")
                elif key == ord('2'):
                    self.switch_zone("shopping")
                elif key == ord('3'):
                    self.switch_zone("billing")
                elif key == ord('i'):
                    self.show_instructions = not self.show_instructions
                elif key == ord('d'):
                    # Debug face database
                    if self.person_tracker:
                        self.person_tracker.debug_face_database()
                
                # Zone-specific controls
                elif self.current_zone == "entrance":
                    if key == ord('r'):
                        if not self.waiting_for_name:
                            print("\n" + "="*50)
                            print("CUSTOMER REGISTRATION")
                            print("="*50)
                            print("Please enter customer name in the terminal and press ENTER")
                            print("Then return to this window and press SPACEBAR to start registration")
                            print("="*50)
                            self.waiting_for_name = True
                    elif key == ord(' ') and self.waiting_for_name:  # Spacebar
                        print("\nEnter customer name:")
                        try:
                            name = input().strip()
                            if name:
                                self.registration_mode = True
                                self.registration_name = name
                                self.waiting_for_name = False
                                print(f"Registration mode activated for: {name}")
                                print("Position face in entrance camera and press ENTER")
                                print("Make sure your face is clearly visible and well-lit")
                            else:
                                print("No name entered. Registration cancelled.")
                                self.waiting_for_name = False
                        except Exception as e:
                            print(f"Error getting input: {e}")
                            print("Registration cancelled.")
                            self.waiting_for_name = False
                    elif key == 13 and self.registration_mode:  # Enter key
                        recognition_results = getattr(self, '_last_recognition_results', [])
                        
                        # Debug: Show what faces were detected
                        print(f"Debug: Found {len(recognition_results)} faces in frame")
                        for i, result in enumerate(recognition_results):
                            print(f"  Face {i}: {result['name']} (confidence: {result.get('confidence', 'N/A')})")
                        
                        # Try to use any face (known or unknown) for registration
                        face_to_register = None
                        if recognition_results:
                            # Prefer unknown faces, but use any face if available
                            unknown_faces = [r for r in recognition_results if r['name'] == 'Unknown']
                            if unknown_faces:
                                face_to_register = unknown_faces[0]
                                print("Using unknown face for registration")
                            else:
                                face_to_register = recognition_results[0]
                                print("Using detected face for registration (may overwrite existing)")
                        
                        if face_to_register:
                            # Get entrance frame for registration
                            entrance_frame = self.camera_manager.get_frame("entrance", 0)
                            if entrance_frame is not None:
                                success = self.register_customer_at_entrance(
                                    entrance_frame, 
                                    len(self.registered_customers) + 1,  # Simple ID assignment
                                    face_to_register['location']
                                )
                                if success:
                                    print("✅ Customer registered successfully!")
                                else:
                                    print("❌ Registration failed")
                            else:
                                print("❌ No entrance camera frame available")
                        else:
                            print("❌ No face detected for registration")
                            print("Try:")
                            print("  - Ensure good lighting")
                            print("  - Position face clearly in entrance camera view")
                            print("  - Move closer/farther from camera")
                            self.registration_mode = False
                            self.registration_name = ""
                
                elif self.current_zone == "billing":
                    if key == ord('b'):
                        print("Generating bill for customer...")
                        bill_result = self.generate_customer_bill()
                        if 'error' in bill_result:
                            print(f"Error: {bill_result['error']}")
                    elif key == ord('p'):
                        print("Processing payment...")
                        if self.finalize_payment():
                            print("Payment completed successfully!")
                        else:
                            print("Payment processing failed")
        
        finally:
            self.camera_manager.stop()
            cv2.destroyAllWindows()

# Import action recognition class if needed
class ActionRecognitionInference:
    """Simplified action recognition inference class"""
    def __init__(self, model_path: str):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.sequence_length = 16
        self.frame_buffer = deque(maxlen=self.sequence_length)
        
        # Load model
        checkpoint = torch.load(model_path, map_location=self.device)
        self.action_to_idx = checkpoint['action_to_idx']
        self.idx_to_action = checkpoint['idx_to_action']
        
        num_classes = len(self.action_to_idx)
        try:
            self.model = LSTMActionRecognizer(num_classes=num_classes)
            self.model.load_state_dict(checkpoint['model_state_dict'])
        except:
            self.model = CNN3D(num_classes=num_classes)
            self.model.load_state_dict(checkpoint['model_state_dict'])
        
        self.model.to(self.device)
        self.model.eval()
        
        # Preprocessing
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        # Action tracking
        self.action_history = deque(maxlen=5)
    
    def preprocess_frame(self, frame: np.ndarray) -> torch.Tensor:
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(frame_rgb)
        return self.transform(pil_image)
    
    def predict_action(self) -> tuple:
        if len(self.frame_buffer) < self.sequence_length:
            return "none", 0.0
        
        sequence = torch.stack(list(self.frame_buffer)).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            outputs = self.model(sequence)
            probabilities = torch.softmax(outputs, dim=1)
            confidence, predicted_idx = torch.max(probabilities, 1)
            
            predicted_action = self.idx_to_action[predicted_idx.item()]
            confidence_score = confidence.item()
        
        return predicted_action, confidence_score
    
    def smooth_predictions(self, action: str, confidence: float) -> tuple:
        self.action_history.append((action, confidence))
        
        action_counts = defaultdict(float)
        for act, conf in self.action_history:
            action_counts[act] += conf
        
        if action_counts:
            smoothed_action = max(action_counts.items(), key=lambda x: x[1])[0]
            smoothed_confidence = action_counts[smoothed_action] / len(self.action_history)
        else:
            smoothed_action, smoothed_confidence = action, confidence
        
        return smoothed_action, smoothed_confidence

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Multi-camera zone-based retail tracking system')
    parser.add_argument('--action_model', default='models/best_action_model.pth',
                       help='Path to trained action recognition model')
    parser.add_argument('--backend_url', default='http://127.0.0.1:8001',
                       help='Backend API URL')
    parser.add_argument('--config', default='camera_config.json',
                       help='Camera configuration file')
    
    args = parser.parse_args()
    
    # Default camera configuration
    default_camera_config = {
        "entrance": {
            "camera_ids": [0],  # Single camera for entrance
            "purpose": "face_registration"
        },
        "shopping": {
            "camera_ids": [1, 2, 3, 4],  # Multiple CCTV cameras
            "purpose": "item_tracking"
        },
        "billing": {
            "camera_ids": [5, 6],  # Two cameras: face recognition + item detection
            "purpose": "billing_verification"
        }
    }
    
    # Load camera configuration
    camera_config = default_camera_config
    if os.path.exists(args.config):
        try:
            with open(args.config, 'r') as f:
                camera_config = json.load(f)
            print(f"Loaded camera configuration from {args.config}")
        except Exception as e:
            print(f"Error loading config file: {e}")
            print("Using default configuration")
    else:
        print("Camera config file not found, using default configuration")
        print("Creating example config file...")
        try:
            with open(args.config, 'w') as f:
                json.dump(default_camera_config, f, indent=2)
            print(f"Example configuration saved to {args.config}")
        except Exception as e:
            print(f"Error creating config file: {e}")
    
    print("\nCamera Configuration:")
    for zone, config in camera_config.items():
        cameras = config.get('camera_ids', [])
        purpose = config.get('purpose', 'general')
        print(f"  {zone.capitalize()}: Cameras {cameras} ({purpose})")
    
    # Create and run system
    system = MultiCameraRetailSystem(camera_config, args.action_model, args.backend_url)
    system.run()

if __name__ == "__main__":
    main()