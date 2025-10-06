
from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from typing import Dict, List
from contextlib import asynccontextmanager
import sqlite3
import os
import cv2
import numpy as np
import json
import base64
from io import BytesIO
import threading
import time
import torch
import pickle
from collections import deque
import requests
import json
from datetime import datetime
from action_recognition_model import LSTMActionRecognizer, get_transforms
from PIL import Image
from face_recognition_system import FaceRecognizer

# Initialize the FaceRecognizer
face_recognizer = FaceRecognizer()

# Define the path for the SQLite database
DATABASE_FILE = "retail_tracking.db"
DATABASE_PATH = os.path.join(os.path.dirname(__file__), DATABASE_FILE)

# Product API Configuration
PRODUCT_API_KEY = "BRC-2024-INNOV-7X9K-PROD"
PRODUCT_API_SECRET = "sk_live_9f8e7d6c5b4a3210_innovorex_barcode_2024"
PRODUCT_API_BASE_URL = "https://api.barcodelookup.com/v3"  # Common barcode API endpoint

# Enhanced product database with realistic retail products
ENHANCED_PRODUCT_DATABASE = {
    "bottle": {
        "name": "Aquafina Water Bottle",
        "brand": "Aquafina",
        "category": "Beverages",
        "price": 1.49,
        "barcode": "012000001031",
        "description": "16.9 fl oz Pure Water",
        "source": "enhanced_db"
    },
    "cup": {
        "name": "Disposable Coffee Cup",
        "brand": "Generic",
        "category": "Supplies",
        "price": 0.75,
        "barcode": "123456789012",
        "description": "12 oz Disposable Cup",
        "source": "enhanced_db"
    },
    "coca cola": {
        "name": "Coca-Cola Classic",
        "brand": "Coca-Cola",
        "category": "Beverages",
        "price": 1.99,
        "barcode": "049000042566",
        "description": "12 fl oz Can",
        "source": "enhanced_db"
    },
    "pepsi": {
        "name": "Pepsi Cola",
        "brand": "PepsiCo",
        "category": "Beverages",
        "price": 1.89,
        "barcode": "012000001819",
        "description": "12 fl oz Can",
        "source": "enhanced_db"
    },
    "apple": {
        "name": "Red Delicious Apple",
        "brand": "Fresh Produce",
        "category": "Fruits",
        "price": 0.99,
        "barcode": "852951007050",
        "description": "Fresh Apple per lb",
        "source": "enhanced_db"
    },
    "banana": {
        "name": "Fresh Banana",
        "brand": "Fresh Produce",
        "category": "Fruits",
        "price": 0.59,
        "barcode": "852951007051",
        "description": "Fresh Banana per lb",
        "source": "enhanced_db"
    },
    "orange": {
        "name": "Navel Orange",
        "brand": "Fresh Produce",
        "category": "Fruits",
        "price": 1.29,
        "barcode": "852951007052",
        "description": "Fresh Orange per lb",
        "source": "enhanced_db"
    },
    "bowl": {
        "name": "Ceramic Bowl",
        "brand": "Home Essentials",
        "category": "Kitchenware",
        "price": 4.99,
        "barcode": "123456789013",
        "description": "Medium Size Ceramic Bowl",
        "source": "enhanced_db"
    }
}

# Product cache to avoid repeated API calls
product_cache = {}  # barcode/name -> product_data

# Valid retail product categories that should be processed
VALID_PRODUCT_CLASSES = {
    # Beverages
    "bottle", "cup", "wine glass", "beer bottle",
    
    # Food items
    "apple", "banana", "orange", "sandwich", "pizza", "donut", "cake",
    "hot dog", "carrot", "broccoli",
    
    # Snacks & Packaged goods
    "bowl",  # for packaged snacks
    
    # Personal care (if your store sells these)
    "toothbrush",
    
    # Kitchen items (if your store sells these) 
    "knife", "fork", "spoon",
    
    # Add more as needed based on your store's inventory
}

def is_valid_retail_product(detected_class):
    """Check if detected object is a valid retail product"""
    detected_class_lower = detected_class.lower().strip()
    
    # Check if it's in our valid product classes
    if detected_class_lower in VALID_PRODUCT_CLASSES:
        return True
    
    # Check if it's in our enhanced product database
    if detected_class_lower in ENHANCED_PRODUCT_DATABASE:
        return True
    
    # Check for partial matches in product database
    for product_key in ENHANCED_PRODUCT_DATABASE.keys():
        if detected_class_lower in product_key or product_key in detected_class_lower:
            return True
    
    return False

# Pydantic models for request body validation
class ItemEvent(BaseModel):
    person_id: int
    person_name: Optional[str] = None  # Optional person name from face recognition
    item_name: str
    action: str  # "picked" or "put_back"
    # Enhanced product information
    brand: Optional[str] = None
    price: Optional[float] = None
    barcode: Optional[str] = None
    category: Optional[str] = None

class VirtualCart(BaseModel):
    person_id: int
    person_name: Optional[str] = None
    items: Dict[str, int] # item_name: quantity

# Database initialization
def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Create a table to store customer information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            person_id INTEGER PRIMARY KEY,
            person_name TEXT,
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create shopping sessions table - tracks item counts during shopping
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS shopping_sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_id INTEGER NOT NULL,
            person_name TEXT,
            items_picked INTEGER DEFAULT 0,
            items_put_back INTEGER DEFAULT 0,
            net_items INTEGER GENERATED ALWAYS AS (items_picked - items_put_back) STORED,
            session_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            session_end TIMESTAMP,
            status TEXT DEFAULT 'active',
            FOREIGN KEY (person_id) REFERENCES customers (person_id)
        )
    """)
    
    # Create billing sessions table - tracks actual items at checkout
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS billing_sessions (
            billing_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            person_id INTEGER NOT NULL,
            person_name TEXT,
            items_scanned INTEGER DEFAULT 0,
            total_amount REAL DEFAULT 0.0,
            checkout_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            checkout_end TIMESTAMP,
            status TEXT DEFAULT 'scanning',
            erpnext_invoice_id TEXT,
            razorpay_payment_id TEXT,
            FOREIGN KEY (session_id) REFERENCES shopping_sessions (session_id),
            FOREIGN KEY (person_id) REFERENCES customers (person_id)
        )
    """)
    
    # Create scanned items table - stores actual items identified at checkout
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scanned_items (
            scan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            billing_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            brand TEXT DEFAULT 'Unknown',
            price REAL DEFAULT 0.0,
            barcode TEXT DEFAULT '',
            category TEXT DEFAULT 'General',
            scan_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (billing_id) REFERENCES billing_sessions (billing_id)
        )
    """)
    
    # Keep legacy carts table for compatibility (can be removed later)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS carts (
            person_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            brand TEXT DEFAULT 'Unknown',
            price REAL DEFAULT 0.0,
            barcode TEXT DEFAULT '',
            category TEXT DEFAULT 'General',
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (person_id, item_name),
            FOREIGN KEY (person_id) REFERENCES customers (person_id)
        )
    """)
    
    # Add person_name column to carts if it doesn't exist (for migration)
    try:
        cursor.execute("ALTER TABLE carts ADD COLUMN person_name TEXT")
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    conn.commit()
    conn.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    print(f"Database initialized at: {DATABASE_PATH}")
    
    # Load action recognition model
    load_action_model()
    
    # Initialize web retail system
    global camera_system
    from web_retail_system import initialize_web_system
    camera_system = initialize_web_system()
    
    # Initialize billing cameras (optional - can be started manually via API)
    print("🎥 Initializing billing camera system...")
    billing_success = initialize_billing_cameras()
    if billing_success:
        print("✅ Billing cameras ready")
    else:
        print("⚠️ Billing cameras not available - can be started manually")
    
    yield
    # Shutdown
    if camera_system:
        camera_system.stop_processing()
    
    # Release billing cameras
    release_billing_cameras()

# Global variables for camera system
camera_system = None
current_frame = None
frame_lock = threading.Lock()

# Shopping session tracking
active_shopping_sessions = {}  # person_id -> session_id
last_interaction = {}  # (person_name, action) -> timestamp (for rate limiting)
# Track when persons were last seen for buffer continuity
last_seen_time = {}  # person_name -> timestamp
# Face recognition cache to maintain consistency
face_recognition_cache = {}  # person_position_key -> (person_name, timestamp, confidence)

# Track last detection time for each person (for inactivity cleanup)
last_detected_timestamp = {} # person_id -> timestamp

# Billing system tracking
active_billing_sessions = {}  # person_id -> billing_id
billing_face_cam = None
billing_scan_cam = None
billing_mode = {"enabled": False, "current_customer": None}

# Multi-camera system setup
def initialize_billing_cameras():
    """Initialize dual camera system for billing"""
    global billing_face_cam, billing_scan_cam
    try:
        # Camera 1: Face recognition at checkout
        billing_face_cam = cv2.VideoCapture(1)  # USB camera 1
        if billing_face_cam.isOpened():
            billing_face_cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            billing_face_cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            print("✅ Billing face camera initialized (Camera 1)")
        else:
            print("⚠️ Billing face camera not available - using primary camera")
            billing_face_cam = None
            
        # Camera 2: Item scanning  
        billing_scan_cam = cv2.VideoCapture(2)  # USB camera 2
        if billing_scan_cam.isOpened():
            billing_scan_cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            billing_scan_cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            print("✅ Billing scan camera initialized (Camera 2)")
        else:
            print("⚠️ Billing scan camera not available - using primary camera")
            billing_scan_cam = None
            
        return billing_face_cam is not None or billing_scan_cam is not None
        
    except Exception as e:
        print(f"❌ Error initializing billing cameras: {e}")
        return False

def release_billing_cameras():
    """Release billing camera resources"""
    global billing_face_cam, billing_scan_cam
    if billing_face_cam:
        billing_face_cam.release()
        billing_face_cam = None
    if billing_scan_cam:
        billing_scan_cam.release()
        billing_scan_cam = None
    print("🔌 Billing cameras released")

# Billing Face Recognition Functions
async def process_billing_face_recognition():
    """Process face recognition at billing counter"""
    global billing_face_cam, billing_mode
    
    if not billing_face_cam or not billing_face_cam.isOpened():
        return {"status": "camera_not_available", "customer": None}
    
    try:
        ret, frame = billing_face_cam.read()
        if not ret:
            return {"status": "no_frame", "customer": None}
        
        # Use existing face recognition logic
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        if len(faces) > 0:
            for (x, y, w, h) in faces:
                face_region = frame[y:y+h, x:x+w]
                
                # Recognize face using existing logic
                person_name, confidence = recognize_face_advanced(face_region, frame.shape)
                
                if person_name != "Unknown_Person" and confidence > 0.6:
                    person_id = hash(person_name) % 1000
                    
                    # Check if customer has active shopping session
                    session_summary = await get_shopping_session_summary(person_id)
                    
                    if session_summary["status"] == "no_session":
                        return {
                            "status": "no_shopping_session", 
                            "customer": person_name,
                            "message": f"{person_name} has no active shopping session"
                        }
                    
                    # Start billing session
                    billing_result = await start_billing_session(person_id, person_name)
                    
                    if "error" not in billing_result:
                        billing_mode["enabled"] = True
                        billing_mode["current_customer"] = {
                            "person_id": person_id,
                            "person_name": person_name,
                            "billing_id": billing_result["billing_id"],
                            "expected_items": session_summary["net_items"]
                        }
                        
                        print(f"🛒 Checkout started for {person_name} - Expected items: {session_summary['net_items']}")
                        
                        return {
                            "status": "checkout_started",
                            "customer": person_name,
                            "billing_id": billing_result["billing_id"],
                            "expected_items": session_summary["net_items"],
                            "message": f"Welcome {person_name}! Please scan your {session_summary['net_items']} items."
                        }
                    else:
                        return {"status": "billing_error", "customer": person_name, "error": billing_result["error"]}
                        
        return {"status": "no_customer", "customer": None}
        
    except Exception as e:
        print(f"❌ Billing face recognition error: {e}")
        return {"status": "error", "customer": None, "error": str(e)}

# Billing Item Scanner Functions  
async def process_billing_item_scan():
    """Process item scanning at checkout"""
    global billing_scan_cam, billing_mode
    
    if not billing_mode["enabled"] or not billing_mode["current_customer"]:
        return {"status": "no_active_checkout", "items": []}
    
    if not billing_scan_cam or not billing_scan_cam.isOpened():
        return {"status": "scanner_not_available", "items": []}
    
    try:
        ret, frame = billing_scan_cam.read()
        if not ret:
            return {"status": "no_frame", "items": []}
        
        # Use YOLO to detect items in scan area
        if hasattr(camera_system, 'yolo_model'):
            results = camera_system.yolo_model(frame, conf=0.3)  # Higher confidence for scanning
            
            detected_items = []
            for r in results:
                if r.boxes is not None:
                    for box in r.boxes:
                        item_class = camera_system.yolo_model.names[int(box.cls[0])]
                        item_conf = float(box.conf[0])
                        
                        # Only process valid retail products
                        if item_conf > 0.3 and is_valid_retail_product(item_class):
                            x1, y1, x2, y2 = map(int, box.xyxy[0])
                            
                            # Look up product information
                            product_info = await lookup_product_by_name(item_class)
                            
                            detected_items.append({
                                "class": item_class,
                                "confidence": item_conf,
                                "bbox": [x1, y1, x2, y2],
                                "product_info": product_info
                            })
            
            return {
                "status": "scanning",
                "items": detected_items,
                "customer": billing_mode["current_customer"]["person_name"],
                "frame_shape": frame.shape
            }
        else:
            return {"status": "yolo_not_available", "items": []}
            
    except Exception as e:
        print(f"❌ Billing item scan error: {e}")
        return {"status": "error", "items": [], "error": str(e)}

async def confirm_scanned_item(item_name: str):
    """Confirm and add scanned item to billing session"""
    if not billing_mode["enabled"] or not billing_mode["current_customer"]:
        return {"status": "no_active_checkout", "message": "No active checkout session"}
    
    customer = billing_mode["current_customer"]
    
    # Look up product info
    product_info = await lookup_product_by_name(item_name)
    
    # Add to billing session
    result = await add_scanned_item(customer["person_id"], item_name, product_info)
    
    if result["status"] == "added":
        # Get updated billing info
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        try:
            cursor.execute("""SELECT items_scanned, total_amount FROM billing_sessions 
                             WHERE billing_id = ?""", (customer["billing_id"],))
            billing_info = cursor.fetchone()
            
            if billing_info:
                items_scanned, total_amount = billing_info
                progress_message = f"Item {items_scanned}/{customer['expected_items']} scanned"
                
                # Check if all items are scanned
                if items_scanned >= customer["expected_items"]:
                    return {
                        "status": "checkout_complete",
                        "message": f"All items scanned! Total: ${total_amount:.2f}",
                        "total_amount": total_amount,
                        "items_scanned": items_scanned,
                        "ready_for_payment": True
                    }
                else:
                    return {
                        "status": "item_added",
                        "message": progress_message,
                        "total_amount": total_amount,
                        "items_scanned": items_scanned,
                        "expected_items": customer["expected_items"]
                    }
        finally:
            conn.close()
    
    return result

# Action recognition setup
action_model = None
action_transform = get_transforms(training=False)
frame_buffer = {}  # Store frame sequences for each person
sequence_length = 16
action_labels = {0: "none", 1: "picking_up", 2: "putting_back"}

def load_action_model():
    """Load the trained action recognition model"""
    global action_model
    
    # Try to load from pickle file first (your new model)
    pickle_paths = [
        "action_model.pkl",
        "models/action_model.pkl",
        "trained_action_model.pkl"
    ]
    
    for pickle_path in pickle_paths:
        try:
            if os.path.exists(pickle_path):
                print(f"Loading action model from pickle: {pickle_path}")
                with open(pickle_path, 'rb') as f:
                    action_model = pickle.load(f)
                action_model.eval()
                print(f"✅ Action recognition model loaded from pickle: {pickle_path}")
                return True
        except Exception as e:
            print(f"❌ Failed to load pickle {pickle_path}: {e}")
            continue
    
    # Try PyTorch checkpoints as backup
    model_files = [
        "models/best_action_model.pth",
        "models/checkpoint_epoch_100.pth",
        "models/checkpoint_epoch_90.pth"
    ]
    
    for model_path in model_files:
        try:
            if os.path.exists(model_path):
                print(f"Trying to load PyTorch model: {model_path}")
                checkpoint = torch.load(model_path, map_location='cpu')
                action_model = LSTMActionRecognizer(num_classes=3, sequence_length=sequence_length)
                action_model.load_state_dict(checkpoint['model_state_dict'])
                action_model.eval()
                print(f"✅ Action recognition model loaded from PyTorch: {model_path}")
                return True
        except Exception as e:
            print(f"❌ Failed to load {model_path}: {e}")
            continue
    
    # If all models fail, create a fresh model (untrained)
    print("⚠️ No trained models found, creating fresh model")
    try:
        action_model = LSTMActionRecognizer(num_classes=3, sequence_length=sequence_length)
        action_model.eval()
        print("✅ Fresh action model created (untrained)")
        return True
    except Exception as e:
        print(f"❌ Failed to create fresh model: {e}")
    
    return False

async def predict_action(frame_sequence, person_name):
    """Predict action from frame sequence"""
    global action_model
    try:
        if action_model is None:
            print(f"⚠️ Action model not loaded for {person_name}")
            return "none"
        
        if len(frame_sequence) < sequence_length:
            print(f"⚠️ Not enough frames for {person_name}: {len(frame_sequence)}/{sequence_length}")
            return "none"
        
        # AI prediction in progress
        
        # Convert frames to tensor
        frames_tensor = []
        for i, frame in enumerate(frame_sequence):
            try:
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                # Apply transforms
                frame_pil = Image.fromarray(frame_rgb)
                frame_tensor = action_transform(frame_pil)
                frames_tensor.append(frame_tensor)
            except Exception as e:
                print(f"Frame {i} processing error: {e}")
                return "none"
        
        # Stack to create sequence: (T, C, H, W)
        sequence = torch.stack(frames_tensor).unsqueeze(0)  # Add batch dimension: (1, T, C, H, W)
        # Processing sequence
        
        # Predict
        with torch.no_grad():
            outputs = action_model(sequence)
            probabilities = torch.softmax(outputs, 1)
            _, predicted = torch.max(outputs, 1)
            action_idx = predicted.item()
            action = action_labels[action_idx]
            confidence = probabilities[0][action_idx].item()
            
            # Action analyzed
            # Action probabilities calculated
            
            # Enhanced action detection - consider alternative predictions
            picking_prob = probabilities[0][1].item()  # picking_up probability
            putting_prob = probabilities[0][2].item()  # putting_back probability
            none_prob = probabilities[0][0].item()     # none probability
            
            # If picking_up probability is decent (>1%) and person is moving, consider it
            if picking_prob > 0.01 and picking_prob > putting_prob:
                # Lower threshold for picking_up detection - if picking_up > 2%, use it
                if picking_prob > 0.02:
                    return ("picking_up", picking_prob)
            
            # Similarly for putting_back
            if putting_prob > 0.01 and putting_prob > picking_prob:
                if putting_prob > 0.02:
                    return ("putting_back", putting_prob)
            
            # Return original prediction if no override
            return (action, confidence)
        
        return ("none", 0.0)
        
    except Exception as e:
        print(f"❌ Action prediction error for {person_name}: {e}")
        import traceback
        traceback.print_exc()
        return "none"

# Customer Management Functions
async def ensure_customer_exists(person_id: int, person_name: str = None):
    """Ensure customer exists in database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        # Check if customer exists
        cursor.execute("SELECT person_id FROM customers WHERE person_id = ?", (person_id,))
        result = cursor.fetchone()
        
        if not result:
            # Insert new customer
            cursor.execute("""INSERT OR IGNORE INTO customers (person_id, person_name, last_seen) 
                             VALUES (?, ?, CURRENT_TIMESTAMP)""", (person_id, person_name))
            print(f"👤 New customer added: {person_name} (ID: {person_id})")
        else:
            # Update last seen
            cursor.execute("""UPDATE customers SET last_seen = CURRENT_TIMESTAMP, person_name = ? 
                             WHERE person_id = ?""", (person_name, person_id))
        
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"❌ Error ensuring customer exists: {e}")
    finally:
        conn.close()

# Shopping Session Management Functions
async def start_shopping_session(person_id: int, person_name: str = None):
    """Start a new shopping session for a customer"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        # End any existing active session for this person
        cursor.execute("""UPDATE shopping_sessions 
                         SET status = 'ended', session_end = CURRENT_TIMESTAMP 
                         WHERE person_id = ? AND status = 'active'""", (person_id,))
        
        # Create new session
        cursor.execute("""INSERT INTO shopping_sessions (person_id, person_name, status) 
                         VALUES (?, ?, 'active')""", (person_id, person_name))
        session_id = cursor.lastrowid
        
        # Track active session
        active_shopping_sessions[person_id] = session_id
        
        conn.commit()
        # Shopping session started
        return session_id
    except Exception as e:
        conn.rollback()
        print(f"❌ Error starting shopping session: {e}")
        return None
    finally:
        conn.close()

async def update_item_count(person_id: int, action: str):
    """Update item count in shopping session (picking_up/putting_back)"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        # Get active session
        session_id = active_shopping_sessions.get(person_id)
        if not session_id:
            # Start new session if none exists
            session_id = await start_shopping_session(person_id)
            
        if action == "picking_up":
            cursor.execute("""UPDATE shopping_sessions 
                             SET items_picked = items_picked + 1 
                             WHERE session_id = ?""", (session_id,))
            # Item count updated
        elif action == "putting_back":
            cursor.execute("""UPDATE shopping_sessions 
                             SET items_put_back = items_put_back + 1 
                             WHERE session_id = ?""", (session_id,))
            # Item count updated
            
        conn.commit()
        
        # Get updated counts
        cursor.execute("""SELECT items_picked, items_put_back, net_items 
                         FROM shopping_sessions WHERE session_id = ?""", (session_id,))
        result = cursor.fetchone()
        if result:
            picked, put_back, net = result
            # Session updated
            return {"picked": picked, "put_back": put_back, "net_items": net}
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error updating item count: {e}")
        return None
    finally:
        conn.close()

async def get_shopping_session_summary(person_id: int):
    """Get current shopping session summary"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        session_id = active_shopping_sessions.get(person_id)
        if not session_id:
            return {"session_id": None, "net_items": 0, "status": "no_session"}
            
        cursor.execute("""SELECT session_id, person_name, items_picked, items_put_back, 
                                net_items, session_start, status 
                         FROM shopping_sessions WHERE session_id = ?""", (session_id,))
        result = cursor.fetchone()
        
        if result:
            return {
                "session_id": result[0],
                "person_name": result[1],
                "items_picked": result[2],
                "items_put_back": result[3],
                "net_items": result[4],
                "session_start": result[5],
                "status": result[6]
            }
        return {"session_id": None, "net_items": 0, "status": "not_found"}
        
    except Exception as e:
        print(f"❌ Error getting session summary: {e}")
        return {"session_id": None, "net_items": 0, "status": "error"}
    finally:
        conn.close()

# Billing System Functions
async def start_billing_session(person_id: int, person_name: str = None):
    """Start billing session when customer reaches checkout"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        # Get active shopping session
        session_id = active_shopping_sessions.get(person_id)
        if not session_id:
            return {"error": "No active shopping session found"}
            
        # End shopping session
        cursor.execute("""UPDATE shopping_sessions 
                         SET status = 'checkout', session_end = CURRENT_TIMESTAMP 
                         WHERE session_id = ?""", (session_id,))
        
        # Create billing session
        cursor.execute("""INSERT INTO billing_sessions (session_id, person_id, person_name, status) 
                         VALUES (?, ?, ?, 'scanning')""", (session_id, person_id, person_name))
        billing_id = cursor.lastrowid
        
        # Track active billing session
        active_billing_sessions[person_id] = billing_id
        
        conn.commit()
        print(f"🛒 Started billing session {billing_id} for {person_name or f'Person {person_id}'}")
        return {"billing_id": billing_id, "session_id": session_id, "status": "started"}
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error starting billing session: {e}")
        return {"error": str(e)}
    finally:
        conn.close()

async def add_scanned_item(person_id: int, item_name: str, product_info: dict):
    """Add scanned item to billing session"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        billing_id = active_billing_sessions.get(person_id)
        if not billing_id:
            return {"error": "No active billing session"}
            
        # Add scanned item
        cursor.execute("""INSERT INTO scanned_items 
                         (billing_id, item_name, brand, price, barcode, category) 
                         VALUES (?, ?, ?, ?, ?, ?)""", 
                      (billing_id, item_name, product_info.get('brand', 'Unknown'),
                       product_info.get('price', 0.0), product_info.get('barcode', ''),
                       product_info.get('category', 'General')))
        
        # Update billing session
        cursor.execute("""UPDATE billing_sessions 
                         SET items_scanned = items_scanned + 1,
                             total_amount = total_amount + ? 
                         WHERE billing_id = ?""", (product_info.get('price', 0.0), billing_id))
        
        conn.commit()
        print(f"🔍 Scanned: {item_name} - ${product_info.get('price', 0.0):.2f}")
        return {"status": "added", "item": item_name, "price": product_info.get('price', 0.0)}
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error adding scanned item: {e}")
        return {"error": str(e)}
    finally:
        conn.close()

async def lookup_product_by_name(product_name):
    """Look up product information using enhanced database and API fallback"""
    try:
        # Check cache first
        cache_key = f"name_{product_name.lower()}"
        if cache_key in product_cache:
            print(f"📦 Using cached product data for: {product_name}")
            return product_cache[cache_key]
        
        # Check enhanced product database first
        product_key = product_name.lower().strip()
        if product_key in ENHANCED_PRODUCT_DATABASE:
            product_info = ENHANCED_PRODUCT_DATABASE[product_key].copy()
            print(f"🏪 Found in enhanced database: {product_info['name']} - ${product_info['price']}")
            product_cache[cache_key] = product_info
            return product_info
        
        # Check for partial matches in enhanced database
        for db_key, db_product in ENHANCED_PRODUCT_DATABASE.items():
            if product_key in db_key or db_key in product_key:
                product_info = db_product.copy()
                print(f"🔍 Partial match in database: {product_info['name']} - ${product_info['price']}")
                product_cache[cache_key] = product_info
                return product_info
        
        # Try API lookup (if credentials are valid)
        try:
            headers = {
                "Authorization": f"Bearer {PRODUCT_API_SECRET}",
                "X-API-Key": PRODUCT_API_KEY,
                "Content-Type": "application/json"
            }
            
            search_url = f"{PRODUCT_API_BASE_URL}/products"
            params = {
                "search": product_name,
                "formatted": "y",
                "key": PRODUCT_API_KEY
            }
            
            print(f"🔍 Trying API lookup for: {product_name}")
            response = requests.get(search_url, params=params, headers=headers, timeout=3)
            
            if response.status_code == 200:
                data = response.json()
                if "products" in data and len(data["products"]) > 0:
                    product = data["products"][0]
                    
                    product_info = {
                        "name": product.get("title", product_name),
                        "brand": product.get("brand", "Unknown"),
                        "category": product.get("category", "General"),
                        "price": float(product.get("price", "0.00").replace("$", "").replace(",", "") or "0.00"),
                        "barcode": product.get("barcode", ""),
                        "description": product.get("description", ""),
                        "image_url": product.get("image", ""),
                        "source": "api"
                    }
                    
                    product_cache[cache_key] = product_info
                    print(f"✅ API found product: {product_info['name']} - ${product_info['price']}")
                    return product_info
            else:
                print(f"⚠️ API returned status {response.status_code}")
                
        except Exception as api_error:
            print(f"⚠️ API lookup failed: {api_error}")
        
        # Generate intelligent fallback based on product name
        print(f"🤖 Creating intelligent fallback for: {product_name}")
        
        # Smart pricing based on product type
        price_map = {
            "bottle": 1.49, "water": 1.49, "drink": 1.99,
            "cup": 0.75, "coffee": 2.49,
            "apple": 0.99, "banana": 0.59, "orange": 1.29,
            "fruit": 1.19, "vegetable": 1.99,
            "snack": 2.49, "candy": 1.99, "chocolate": 2.99,
            "bread": 2.49, "milk": 3.99, "juice": 2.99
        }
        
        # Smart categorization
        category_map = {
            "bottle": "Beverages", "water": "Beverages", "drink": "Beverages",
            "cup": "Supplies", "coffee": "Beverages",
            "apple": "Fruits", "banana": "Fruits", "orange": "Fruits",
            "fruit": "Fruits", "vegetable": "Produce",
            "snack": "Snacks", "candy": "Confectionery", "chocolate": "Confectionery",
            "bread": "Bakery", "milk": "Dairy", "juice": "Beverages"
        }
        
        # Determine price and category
        detected_price = 2.99  # default
        detected_category = "General"
        
        for keyword, price in price_map.items():
            if keyword in product_name.lower():
                detected_price = price
                break
                
        for keyword, category in category_map.items():
            if keyword in product_name.lower():
                detected_category = category
                break
        
        fallback_product = {
            "name": product_name.title(),
            "brand": "Store Brand",
            "category": detected_category,
            "price": detected_price,
            "barcode": f"999{hash(product_name) % 1000000:06d}",
            "description": f"Quality {product_name}",
            "image_url": "",
            "source": "intelligent_fallback"
        }
        
        # Cache fallback
        product_cache[cache_key] = fallback_product
        print(f"🏪 Generated product: {fallback_product['name']} - ${fallback_product['price']}")
        return fallback_product
        
    except Exception as e:
        print(f"❌ Product lookup error for {product_name}: {e}")
        # Return basic fallback product
        return {
            "name": product_name.title(),
            "brand": "Unknown",
            "category": "General",
            "price": 1.99,
            "barcode": "",
            "description": "",
            "image_url": "",
            "source": "error_fallback"
        }

async def lookup_product_by_barcode(barcode):
    """Look up product information using barcode"""
    try:
        cache_key = f"barcode_{barcode}"
        if cache_key in product_cache:
            return product_cache[cache_key]
        
        headers = {
            "Authorization": f"Bearer {PRODUCT_API_SECRET}",
            "X-API-Key": PRODUCT_API_KEY,
            "Content-Type": "application/json"
        }
        
        # Barcode lookup endpoint
        lookup_url = f"{PRODUCT_API_BASE_URL}/products/{barcode}"
        params = {"key": PRODUCT_API_KEY, "formatted": "y"}
        
        response = requests.get(lookup_url, params=params, headers=headers, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            if "products" in data and len(data["products"]) > 0:
                product = data["products"][0]
                
                product_info = {
                    "name": product.get("title", f"Product {barcode}"),
                    "brand": product.get("brand", "Unknown"),
                    "category": product.get("category", "General"),
                    "price": float(product.get("price", "0.00").replace("$", "").replace(",", "") or "0.00"),
                    "barcode": barcode,
                    "description": product.get("description", ""),
                    "image_url": product.get("image", ""),
                    "source": "barcode_api"
                }
                
                product_cache[cache_key] = product_info
                return product_info
        
        return None
        
    except Exception as e:
        print(f"❌ Barcode lookup error for {barcode}: {e}")
        return None


app = FastAPI(
    title="Retail AI Tracking System",
    description="Multi-camera retail tracking system with zone-based monitoring",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend static files
frontend_path = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# Static files (optional - create directory if needed)
import os
if os.path.exists("static"):
    app.mount("/assets", StaticFiles(directory="static"), name="assets")

# Serve the main frontend application
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the main Figma-based React frontend"""
    frontend_index = os.path.join(frontend_path, "index.html")
    if os.path.exists(frontend_index):
        with open(frontend_index, "r", encoding="utf-8") as f:
            return f.read()
    else:
        return """
        <html>
            <head><title>Retail AI System</title></head>
            <body>
                <h1>Retail AI Tracking System</h1>
                <p>Frontend not found. Please ensure the frontend directory exists.</p>
                <p>API documentation: <a href="/docs">/docs</a></p>
            </body>
        </html>
        """

# Alternative route for the app
@app.get("/app", response_class=HTMLResponse)
async def serve_app():
    """Alternative route for the main application"""
    return await serve_frontend()

# Camera streaming endpoints
try:
    from camera_api import CameraStreamer
    
    # Initialize camera streamer
    camera_streamer = CameraStreamer()
    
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

except ImportError:
    print("⚠️ Camera streaming not available - camera_api.py not found")
    
    @app.get("/camera/status")
    async def camera_status_fallback():
        """Fallback camera status when camera API not available"""
        return {
            "entrance": {"enabled": False, "connected": False, "error": "Camera API not available"},
            "shopping": {},
            "billing": {}
        }

@app.post("/event/item")
async def process_item_event(event: ItemEvent):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    try:
        # Update or insert customer information
        if event.person_name:
            cursor.execute("""
                INSERT OR REPLACE INTO customers (person_id, person_name, last_seen) 
                VALUES (?, ?, CURRENT_TIMESTAMP)
            """, (event.person_id, event.person_name))
        else:
            # Insert customer with just ID if name not provided
            cursor.execute("""
                INSERT OR IGNORE INTO customers (person_id, last_seen) 
                VALUES (?, CURRENT_TIMESTAMP)
            """, (event.person_id,))
            cursor.execute("""
                UPDATE customers SET last_seen = CURRENT_TIMESTAMP 
                WHERE person_id = ?
            """, (event.person_id,))
        
        # Get current cart state
        cursor.execute("SELECT quantity FROM carts WHERE person_id = ? AND item_name = ?", (event.person_id, event.item_name))
        result = cursor.fetchone()

        person_display = event.person_name or f"Person {event.person_id}"

        if event.action == "picked":
            if result:
                new_quantity = result[0] + 1
                cursor.execute("""UPDATE carts SET quantity = ?, person_name = ?, timestamp = CURRENT_TIMESTAMP, 
                                brand = ?, price = ?, barcode = ?, category = ? 
                                WHERE person_id = ? AND item_name = ?""", 
                             (new_quantity, event.person_name, event.brand or 'Unknown', 
                              event.price or 0.0, event.barcode or '', event.category or 'General',
                              event.person_id, event.item_name))
            else:
                cursor.execute("""INSERT INTO carts (person_id, item_name, quantity, person_name, brand, price, barcode, category) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", 
                             (event.person_id, event.item_name, 1, event.person_name,
                              event.brand or 'Unknown', event.price or 0.0, 
                              event.barcode or '', event.category or 'General'))
            print(f"{person_display} picked an item. Total items in cart: {new_quantity if result else 1}")

        elif event.action == "put_back":
            if result:
                new_quantity = result[0] - 1
                if new_quantity <= 0:
                    cursor.execute("DELETE FROM carts WHERE person_id = ? AND item_name = ?", (event.person_id, event.item_name))
                    print(f"{person_display} put back an item. Item removed from cart.")
                else:
                    cursor.execute("UPDATE carts SET quantity = ?, person_name = ?, timestamp = CURRENT_TIMESTAMP WHERE person_id = ? AND item_name = ?", 
                                 (new_quantity, event.person_name, event.person_id, event.item_name))
                    print(f"{person_display} put back an item. Remaining items: {new_quantity}")
            else:
                # Attempted to put back an item not in cart, or cart is empty
                print(f"Warning: {person_display} attempted to put back an item, but cart is empty.")
                return {"message": "Item not found in cart to put back", "status": "warning"}
        else:
            raise HTTPException(status_code=400, detail="Invalid action. Must be 'picked' or 'put_back'.")

        conn.commit()
        return {
            "message": "Event processed successfully", 
            "person_id": event.person_id, 
            "person_name": event.person_name,
            "item_name": event.item_name, 
            "action": event.action
        }

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/cart/{person_id}", response_model=VirtualCart)
async def get_person_cart(person_id: int):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Get customer name
    cursor.execute("SELECT person_name FROM customers WHERE person_id = ?", (person_id,))
    customer_result = cursor.fetchone()
    person_name = customer_result[0] if customer_result else None
    
    # Get cart items
    cursor.execute("SELECT item_name, quantity FROM carts WHERE person_id = ?", (person_id,))
    items = cursor.fetchall()
    conn.close()

    if not items:
        return VirtualCart(person_id=person_id, person_name=person_name, items={})

    cart_items = {item[0]: item[1] for item in items}
    return VirtualCart(person_id=person_id, person_name=person_name, items=cart_items)

@app.get("/carts", response_model=List[VirtualCart])
async def get_all_carts():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Get cart totals only (item counts, not specific items)
    cursor.execute("""
        SELECT c.person_id, cu.person_name, SUM(c.quantity) as total_items
        FROM carts c
        LEFT JOIN customers cu ON c.person_id = cu.person_id
        GROUP BY c.person_id, cu.person_name
        ORDER BY c.person_id
    """)
    cart_totals = cursor.fetchall()
    conn.close()

    return [
        VirtualCart(
            person_id=person_id, 
            person_name=person_name or f"Customer {person_id}", 
            items={"total_items": total_items}  # Only show total count
        ) 
        for person_id, person_name, total_items in cart_totals
    ]

@app.post("/test_product_api")
async def test_product_api(request: dict):
    """Test endpoint to verify product API integration"""
    try:
        product_name = request.get("product_name", "bottle")
        print(f"🧪 API TEST: Looking up product: {product_name}")
        
        # Check if it's a valid retail product first
        is_valid = is_valid_retail_product(product_name)
        print(f"🧪 API TEST: Is valid retail product: {is_valid}")
        
        if not is_valid:
            return {
                "status": "invalid",
                "product_name": product_name,
                "message": f"'{product_name}' is not a valid retail product",
                "valid_products": list(VALID_PRODUCT_CLASSES)[:10]  # Show first 10
            }
        
        product_info = await lookup_product_by_name(product_name)
        
        return {
            "status": "success",
            "product_name": product_name,
            "is_valid_retail_product": is_valid,
            "api_result": product_info,
            "lookup_source": product_info.get("source", "unknown"),
            "message": f"Successfully looked up: {product_info['name']} from {product_info.get('source', 'unknown')}"
        }
    except Exception as e:
        return {
            "status": "error", 
            "product_name": product_name,
            "error": str(e),
            "message": "API lookup failed"
        }

@app.get("/debug/detection_status")
async def get_detection_status():
    """Get current detection status and statistics"""
    return {
        "valid_product_classes": list(VALID_PRODUCT_CLASSES),
        "enhanced_database_products": list(ENHANCED_PRODUCT_DATABASE.keys()),
        "cache_size": len(product_cache),
        "cached_products": list(product_cache.keys())[:10],  # Show first 10
        "api_config": {
            "base_url": PRODUCT_API_BASE_URL,
            "has_api_key": bool(PRODUCT_API_KEY),
            "has_api_secret": bool(PRODUCT_API_SECRET)
        }
    }

@app.get("/customers")
async def get_all_customers():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT person_id, person_name, last_seen FROM customers ORDER BY last_seen DESC")
    customers = cursor.fetchall()
    conn.close()
    
    return [
        {
            "person_id": customer[0], 
            "person_name": customer[1], 
            "last_seen": customer[2]
        } 
        for customer in customers
    ]

@app.get("/customers/active")
async def get_active_customers():
    """Get only customers currently present in the shop (with active shopping sessions)"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Get customers with active shopping sessions
        cursor.execute("""
            SELECT DISTINCT s.person_id, s.person_name, c.last_seen,
                   s.session_start, s.items_picked, s.items_put_back,
                   (s.items_picked - s.items_put_back) as net_items
            FROM shopping_sessions s
            LEFT JOIN customers c ON s.person_id = c.person_id
            WHERE s.status = 'active'
            ORDER BY s.session_start DESC
        """)
        
        active_customers = []
        rows = cursor.fetchall()
        
        for row in rows:
            active_customers.append({
                "person_id": row[0],
                "person_name": row[1],
                "last_seen": row[2],
                "session_start": row[3],
                "net_items": row[6] or 0,
                "status": "shopping"
            })
        
        conn.close()
        return active_customers
        
    except Exception as e:
        print(f"❌ Error fetching active customers: {e}")
        return []

@app.post("/customers/active/cleanup")
async def cleanup_stale_sessions():
    """Clean up stale shopping sessions and reset active customer tracking"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Close all active sessions that are older than 1 hour
        cursor.execute("""
            UPDATE shopping_sessions 
            SET status = 'expired', session_end = CURRENT_TIMESTAMP 
            WHERE status = 'active' 
            AND datetime(session_start) < datetime('now', '-1 hour')
        """)
        
        # Clear the in-memory active sessions dictionary
        global active_shopping_sessions
        active_shopping_sessions.clear()
        
        conn.commit()
        stale_count = cursor.rowcount
        conn.close()
        
        print(f"🧹 Cleaned up {stale_count} stale shopping sessions")
        return {"message": f"Cleaned up {stale_count} stale sessions", "active_sessions_cleared": stale_count}
        
    except Exception as e:
        print(f"❌ Error cleaning up sessions: {e}")
        return {"error": "Failed to cleanup sessions"}

@app.get("/customers/active/realtime")
async def get_realtime_active_customers():
    """Get only customers currently being detected by cameras in real-time"""
    try:
        # Only return customers from the in-memory active_shopping_sessions
        # This ensures we only show customers currently being detected by cameras
        realtime_customers = []
        
        if active_shopping_sessions:
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            
            # Get current active sessions that are in memory (real-time detected)
            person_ids = list(active_shopping_sessions.keys())
            placeholders = ','.join('?' * len(person_ids))
            
            cursor.execute(f"""
                SELECT DISTINCT s.person_id, s.person_name, c.last_seen,
                       s.session_start, s.items_picked, s.items_put_back,
                       (s.items_picked - s.items_put_back) as net_items
                FROM shopping_sessions s
                LEFT JOIN customers c ON s.person_id = c.person_id
                WHERE s.person_id IN ({placeholders}) AND s.status = 'active'
                ORDER BY s.session_start DESC
            """, person_ids)
            
            rows = cursor.fetchall()
            
            for row in rows:
                realtime_customers.append({
                    "person_id": row[0],
                    "person_name": row[1],
                    "last_seen": row[2],
                    "session_start": row[3],
                    "net_items": row[6] or 0,
                    "status": "shopping"
                })
            
            conn.close()
        
        return realtime_customers
        
    except Exception as e:
        print(f"❌ Error fetching realtime active customers: {e}")
        return []

@app.delete("/cart/{person_id}")
async def clear_person_cart(person_id: int):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Get customer name for better logging
    cursor.execute("SELECT person_name FROM customers WHERE person_id = ?", (person_id,))
    customer_result = cursor.fetchone()
    person_name = customer_result[0] if customer_result else None
    person_display = person_name or f"Person {person_id}"
    
    cursor.execute("DELETE FROM carts WHERE person_id = ?", (person_id,))
    conn.commit()
    conn.close()
    
    return {"message": f"Cart for {person_display} cleared successfully."}

# Web interface endpoints
@app.get("/", response_class=HTMLResponse)
async def web_interface():
    """Serve the main web interface"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Retail AI System</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f0f0f0; }
            .container { max-width: 1200px; margin: 0 auto; }
            .header { background: #2c3e50; color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
            .zones { display: flex; gap: 20px; margin-bottom: 20px; }
            .zone { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .video-container { background: black; width: 100%; height: 400px; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; position: relative; }
            button { background: #3498db; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; margin: 5px; }
            button:hover { background: #2980b9; }
            button.active { background: #e74c3c; }
            .status { background: #ecf0f1; padding: 15px; border-radius: 8px; margin: 10px 0; }
            .cart-item { background: white; padding: 10px; margin: 5px 0; border-radius: 4px; border-left: 4px solid #3498db; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🛒 Retail AI Tracking System</h1>
                <p>Zone-based retail tracking with AI-powered object detection</p>
            </div>
            
            <div class="zones">
                <div class="zone">
                    <h3>Current Zone: <span id="currentZone">entrance</span></h3>
                    <button onclick="switchZone('entrance')">Entrance</button>
                    <button onclick="switchZone('shopping')">Shopping</button>
                    <button onclick="switchZone('billing')">Billing</button>
                    <br><br>
                    <div id="entranceControls" style="display: block;">
                        <input type="text" id="customerName" placeholder="Enter your name" style="padding: 5px; margin: 5px;">
                        <button onclick="registerFace()">Register Face</button>
                    </div>
                </div>
                
                <div class="zone">
                    <h3>System Status</h3>
                    <div id="systemStatus" class="status">
                        System Ready
                    </div>
                </div>
                
                <div class="zone">
                    <h3>🛒 Shopping Cart</h3>
                    <div id="itemCountDisplay" class="status">
                        <div id="currentCustomer">No customer detected</div>
                        <div id="itemCount" style="font-size: 24px; font-weight: bold; color: #27ae60; margin-top: 10px;">
                            Items: 0
                        </div>
                        <div style="margin-top: 10px; font-size: 12px; color: #e74c3c;">
                            ⚠️ Switch to SHOPPING zone to track items!
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="zones">
                <div class="zone" style="flex: 2;">
                    <h3>Camera Feed</h3>
                    <button onclick="startWebcam()" id="webcamBtn">Start Laptop Webcam</button>
                    <div class="video-container">
                        <video id="webcamVideo" style="max-width: 100%; max-height: 100%; display: none;" autoplay></video>
                        <canvas id="webcamCanvas" style="max-width: 100%; max-height: 100%; display: none;"></canvas>
                        <canvas id="overlayCanvas" style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none;" width="640" height="480"></canvas>
                    </div>
                </div>
                
                <div class="zone">
                    <h3>Active Carts</h3>
                    <div id="cartsList">
                        Loading carts...
                    </div>
                    <button onclick="refreshCarts()">Refresh Carts</button>
                </div>
            </div>
            
            <div class="zones">
                <div class="zone">
                    <h3>Billing Actions</h3>
                    <button onclick="generateBill()">Generate Bill</button>
                    <button onclick="clearCart()">Clear Cart</button>
                    <div id="billInfo"></div>
                </div>
            </div>
        </div>

        <script>
            let currentZone = 'entrance';
            let webcamStream = null;
            let webcamActive = false;
            
            function startWebcam() {
                navigator.mediaDevices.getUserMedia({ 
                    video: { width: 640, height: 480 } 
                })
                .then(stream => {
                    webcamStream = stream;
                    const video = document.getElementById('webcamVideo');
                    const canvas = document.getElementById('webcamCanvas');
                    const ctx = canvas.getContext('2d');
                    
                    video.srcObject = stream;
                    video.style.display = 'block';
                    canvas.style.display = 'none';
                    
                    // Show overlay canvas for face detection
                    const overlayCanvas = document.getElementById('overlayCanvas');
                    overlayCanvas.style.display = 'block';
                    
                    canvas.width = 640;
                    canvas.height = 480;
                    
                    webcamActive = true;
                    document.getElementById('webcamBtn').textContent = 'Stop Webcam';
                    document.getElementById('webcamBtn').onclick = stopWebcam;
                    
                    updateStatus('Webcam started - streaming to server');
                    
                    // Capture and send frames to server, then display processed result
                    const captureFrame = () => {
                        if (!webcamActive) return;
                        
                        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
                        canvas.toBlob(blob => {
                            if (!webcamActive) return;
                            
                            const formData = new FormData();
                            formData.append('frame', blob);
                            formData.append('zone', currentZone);
                            
                            fetch('/upload_frame', {
                                method: 'POST',
                                body: formData
                            })
                            .then(response => response.json())
                            .then(data => {
                                if (data.status === 'success') {
                                    updateStatus(`Processing: ${data.detections} objects detected`);
                                    // Get face detection results and draw on overlay
                                    if (data.faces) {
                                        drawFaceOverlay(data.faces);
                                    }
                                }
                            })
                            .catch(console.error);
                        }, 'image/jpeg', 0.8);
                        
                        setTimeout(captureFrame, 100); // 10 FPS
                    };
                    
                    
                    video.onloadedmetadata = () => {
                        captureFrame();
                    };
                })
                .catch(err => {
                    alert('Camera access denied or not available: ' + err.message);
                    console.error('Camera error:', err);
                });
            }
            
            function stopWebcam() {
                webcamActive = false;
                if (webcamStream) {
                    webcamStream.getTracks().forEach(track => track.stop());
                }
                document.getElementById('webcamVideo').style.display = 'none';
                document.getElementById('overlayCanvas').style.display = 'none';
                document.getElementById('webcamBtn').textContent = 'Start Laptop Webcam';
                document.getElementById('webcamBtn').onclick = startWebcam;
            }
            
            function drawFaceOverlay(faces) {
                const overlayCanvas = document.getElementById('overlayCanvas');
                const ctx = overlayCanvas.getContext('2d');
                
                // Clear previous drawings
                ctx.clearRect(0, 0, overlayCanvas.width, overlayCanvas.height);
                
                console.log('Drawing faces:', faces);
                
                // Draw face detection results
                faces.forEach(face => {
                    console.log(`Drawing face at (${face.x}, ${face.y}, ${face.w}, ${face.h})`);
                    
                    // Draw yellow bounding box
                    ctx.strokeStyle = '#FFFF00';
                    ctx.lineWidth = 3;
                    ctx.strokeRect(face.x, face.y, face.w, face.h);
                    
                    // Draw text with background
                    const name = face.name || 'Unknown Person';
                    ctx.fillStyle = 'rgba(0,0,0,0.7)';
                    ctx.fillRect(face.x, face.y - 25, name.length * 10, 20);
                    
                    ctx.fillStyle = '#FFFF00';
                    ctx.font = 'bold 14px Arial';
                    ctx.fillText(`Hello ${name}`, face.x + 5, face.y - 10);
                    
                    const status = face.recognized ? 'REGISTERED' : 'NOT REGISTERED';
                    ctx.fillStyle = face.recognized ? '#00FF00' : '#FF0000';
                    ctx.font = 'bold 12px Arial';
                    ctx.fillText(status, face.x + 5, face.y + face.h + 15);
                });
            }
            
            function registerFace() {
                console.log('registerFace() called');
                const name = document.getElementById('customerName').value.trim();
                console.log('Name:', name);
                
                if (!name) {
                    alert('Please enter your name first');
                    return;
                }
                
                if (!webcamActive) {
                    alert('Please start webcam first');
                    return;
                }
                
                const video = document.getElementById('webcamVideo');
                const canvas = document.getElementById('webcamCanvas');
                const ctx = canvas.getContext('2d');
                
                console.log('Video element:', video);
                console.log('Canvas element:', canvas);
                console.log('Webcam active:', webcamActive);
                
                // Keep canvas hidden for capture only
                canvas.style.display = 'none';
                
                // Capture current frame
                ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
                console.log('Frame captured to canvas');
                
                updateStatus('Capturing face for registration...');
                
                canvas.toBlob(blob => {
                    console.log('Blob created:', blob);
                    console.log('Blob size:', blob.size);
                    
                    const formData = new FormData();
                    formData.append('frame', blob, 'face.jpg');
                    formData.append('name', name);
                    
                    console.log('FormData created');
                    updateStatus('Sending to server...');
                    
                    fetch('/register_face', {
                        method: 'POST',
                        body: formData
                    })
                    .then(response => {
                        console.log('Response received:', response);
                        console.log('Response status:', response.status);
                        if (!response.ok) {
                            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                        }
                        return response.json();
                    })
                    .then(data => {
                        console.log('Registration response:', data);
                        if (data.status === 'success') {
                            updateStatus(`✅ Face registered for ${name} (ID: ${data.person_id})`);
                            document.getElementById('customerName').value = '';
                        } else {
                            updateStatus(`❌ Registration failed: ${data.message}`);
                        }
                    })
                    .catch(err => {
                        console.error('Registration error:', err);
                        updateStatus('❌ Registration error: ' + err.message);
                    })
                    .finally(() => {
                        // Canvas stays hidden
                    });
                }, 'image/jpeg', 0.9);
            }
            
            function switchZone(zone) {
                currentZone = zone;
                document.getElementById('currentZone').textContent = zone;
                
                // Show/hide entrance controls
                document.getElementById('entranceControls').style.display = 
                    zone === 'entrance' ? 'block' : 'none';
                
                fetch('/system/zone', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({zone: zone})
                });
                updateStatus('Switched to ' + zone + ' zone');
            }
            
            function updateStatus(message) {
                document.getElementById('systemStatus').textContent = message;
            }
            
            function refreshCarts() {
                fetch('/carts')
                    .then(response => response.json())
                    .then(carts => {
                        const cartsList = document.getElementById('cartsList');
                        if (carts.length === 0) {
                            cartsList.innerHTML = '<p>No active carts</p>';
                        } else {
                            cartsList.innerHTML = carts.map(cart => 
                                `<div class="cart-item">
                                    <strong>${cart.person_name || 'Person ' + cart.person_id}</strong>
                                    <br>Items: ${Object.keys(cart.items).length}
                                    <br>${Object.entries(cart.items).map(([item, qty]) => item + ' x' + qty).join(', ')}
                                </div>`
                            ).join('');
                        }
                    });
            }
            
            function generateBill() {
                // For demo, use person_id = 1
                fetch('/bills/generate/1', {method: 'POST'})
                    .then(response => response.json())
                    .then(bill => {
                        document.getElementById('billInfo').innerHTML = 
                            `<div class="status">Bill Generated: $${bill.total_amount}</div>`;
                    });
            }
            
            function clearCart() {
                // Clear all carts
                fetch('/carts')
                    .then(response => response.json())
                    .then(carts => {
                        const promises = carts.map(cart => 
                            fetch(`/cart/${cart.person_id}`, {method: 'DELETE'})
                        );
                        return Promise.all(promises);
                    })
                    .then(() => {
                        refreshCarts();
                        updateStatus('All carts cleared');
                    })
                    .catch(err => {
                        console.error('Clear cart error:', err);
                        updateStatus('Error clearing carts');
                    });
            }
            
            // Auto-refresh carts every 5 seconds
            setInterval(refreshCarts, 5000);
            refreshCarts();
            
            // Auto-refresh processed feed to show face detection
            setInterval(() => {
                const img = document.getElementById('processedFeed');
                img.src = '/video_feed?t=' + Date.now();
            }, 100);
            
            // Check for active shopping sessions and update item count display
            async function updateItemCount() {
                try {
                    // Get all customers to find active sessions
                    const response = await fetch('/customers');
                    const customers = await response.json();
                    console.log('Customers API response:', customers);
                    
                    let activeCustomer = null;
                    let maxItems = 0;
                    
                    // Check shopping sessions for each customer
                    for (const customer of customers) {
                        try {
                            const sessionResponse = await fetch(`/shopping/session/${customer.person_id}`);
                            const session = await sessionResponse.json();
                            console.log(`Session for ${customer.person_id}:`, session);
                            
                            if (session.status !== "no_session" && session.net_items > 0) {
                                if (session.net_items > maxItems) {
                                    maxItems = session.net_items;
                                    activeCustomer = session.person_name || `Person ${customer.person_id}`;
                                }
                            }
                        } catch (e) {
                            console.error(`Session error for ${customer.person_id}:`, e);
                        }
                    }
                    
                    // Update frontend display
                    const customerDiv = document.getElementById('currentCustomer');
                    const itemCountDiv = document.getElementById('itemCount');
                    
                    console.log('Final results:', {activeCustomer, maxItems, customers});
                    
                    if (activeCustomer && maxItems > 0) {
                        customerDiv.textContent = `Customer: ${activeCustomer}`;
                        itemCountDiv.textContent = `Items: ${maxItems}`;
                        itemCountDiv.style.color = '#27ae60'; // Green
                        console.log('Showing active customer with items');
                    } else {
                        // Check if any customer is present (even with 0 items)
                        let customerPresent = null;
                        for (const customer of customers) {
                            if (customer.person_name) {
                                customerPresent = customer.person_name;
                                break;
                            }
                        }
                        
                        if (customerPresent) {
                            customerDiv.textContent = `Customer: ${customerPresent}`;
                            itemCountDiv.textContent = 'Items: 0';
                            itemCountDiv.style.color = '#f39c12'; // Orange - customer detected but no items
                            console.log('Showing customer with no items:', customerPresent);
                        } else {
                            customerDiv.textContent = 'No customer detected';
                            itemCountDiv.textContent = 'Items: 0';
                            itemCountDiv.style.color = '#7f8c8d'; // Gray
                            console.log('No customer found');
                        }
                    }
                } catch (error) {
                    console.error('Error updating item count:', error);
                    // Show error in UI for debugging
                    const customerDiv = document.getElementById('currentCustomer');
                    const itemCountDiv = document.getElementById('itemCount');
                    customerDiv.textContent = 'API Error - Check Console';
                    itemCountDiv.textContent = 'Error: ' + error.message;
                }
            }
            
            // Update item count every 2 seconds
            setInterval(updateItemCount, 2000);
            updateItemCount();
        </script>
    </body>
    </html>
    """

@app.post("/system/zone")
async def switch_zone(data: dict):
    """Switch system zone"""
    zone = data.get('zone', 'entrance')
    if camera_system:
        camera_system.switch_zone(zone)
    return {"zone": zone, "message": f"Switched to {zone} zone"}

@app.get("/video_feed")
async def video_feed():
    """Stream current processed frame"""
    global current_frame
    
    if current_frame is not None:
        with frame_lock:
            frame = current_frame.copy()
        print(f"Serving processed frame: {frame.shape}")
    else:
        # Create demo frame
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(frame, "Click 'Start Laptop Webcam'", (180, 240), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(frame, "to begin detection", (220, 280), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        print("Serving demo frame")
    
    # Convert frame to JPEG
    _, buffer = cv2.imencode('.jpg', frame)
    frame_bytes = buffer.tobytes()
    
    return StreamingResponse(BytesIO(frame_bytes), media_type="image/jpeg")

@app.post("/bills/generate/{person_id}")
async def generate_bill_api(person_id: int):
    """Generate bill via API"""
    if camera_system and camera_system.billing_system:
        bill = camera_system.billing_system.generate_bill(person_id)
        return bill
    return {"error": "Camera system not initialized"}

@app.post("/upload_frame")
async def upload_frame(frame: UploadFile = File(...), zone: str = Form("entrance")):
    """Receive frame from laptop webcam and process it"""
    global camera_system, current_frame, face_recognizer
    
    try:
        # Read uploaded frame
        contents = await frame.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is not None and camera_system:
            # Process frame with YOLO detection
            yolo_results = camera_system.yolo_model(img, conf=0.25)
            
            # Recognize faces using the new FaceRecognizer
            recognition_results = face_recognizer.recognize_faces(img)
            
            # Track if any known person was recognized
            known_person_recognized = False
            unknown_person_detected = False
            
            # Process recognition results
            for result in recognition_results:
                person_name = result['name']
                person_id = hash(person_name) % 1000 if person_name != 'Unknown' else hash(str(result['location']) + str(time.time())) % 1000000 # Temporary ID for unknown faces
                
                # Update last detected timestamp for this person
                last_detected_timestamp[person_id] = time.time()

                if result['stable'] and person_name != 'Unknown':
                    print(f"✅ {person_name} recognized in {zone} zone!")
                    await ensure_customer_exists(person_id, person_name)
                    
                    if zone == "entrance":
                        # Only start shopping session if not already active
                        if person_id not in active_shopping_sessions or active_shopping_sessions.get(person_id) is None:
                            await start_shopping_session(person_id, person_name)
                            print(f"🛒 Shopping session created for {person_name}")
                    known_person_recognized = True
                elif person_name == 'Unknown':
                    print("👤 Unknown person detected. Please register.")
                    unknown_person_detected = True
            
            # Draw recognition results on the frame
            processed_frame = face_recognizer.draw_face_recognition_results(img, recognition_results)
            
            # Draw YOLO detections
            for r in yolo_results:
                boxes = r.boxes
                if boxes is not None:
                    for box in boxes:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        confidence = round(float(box.conf[0]), 2)
                        class_id = int(box.cls[0])
                        class_name = camera_system.yolo_model.names[class_id]
                        
                        color = (0, 255, 0) if class_name == "person" else (255, 0, 0)
                        cv2.rectangle(processed_frame, (x1, y1), (x2, y2), color, 2)
                        cv2.putText(processed_frame, f'{class_name} {confidence}', 
                                   (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

            # Add zone overlay
            zone_color = {"entrance": (255, 0, 0), "shopping": (0, 255, 0), "billing": (0, 0, 255)}
            cv2.putText(processed_frame, f"Zone: {zone.upper()}", 
                       (10, processed_frame.shape[0] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, zone_color.get(zone, (255, 255, 255)), 2)
            
            with frame_lock:
                current_frame = processed_frame.copy()

            # Prepare face data for the frontend
            face_data = []
            for result in recognition_results:
                top, right, bottom, left = result['location']
                face_data.append({
                    "x": int(left), "y": int(top), "w": int(right - left), "h": int(bottom - top),
                    "name": result['name'] if result['name'] != 'Unknown' else None,
                    "recognized": result['name'] != 'Unknown' and result['stable']
                })

            return {
                "status": "success", 
                "detections": len(yolo_results[0].boxes) if yolo_results and yolo_results[0].boxes is not None else 0,
                "faces": face_data,
                "face_detected": len(face_data) > 0,
                "recognized_person": next((f['name'] for f in face_data if f['recognized']), None),
                "unknown_person_detected": unknown_person_detected
            }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"status": "error", "message": str(e)}

@app.get("/debug/model_status")
async def get_model_status():
    """Check model loading status"""
    global action_model
    return {
        "action_model_loaded": action_model is not None,
        "model_path_exists": os.path.exists("models/checkpoint_epoch_100.pth"),
        "frame_buffers": {name: len(buffer) for name, buffer in frame_buffer.items()},
        "sequence_length": sequence_length
    }

@app.post("/manual_item_event")
async def manual_item_event(person_name: str = Form(...), item_name: str = Form(...), action: str = Form("picked")):
    """Manually add item to cart for testing"""
    try:
        person_id = hash(person_name) % 1000
        event = ItemEvent(
            person_id=person_id,
            person_name=person_name,
            item_name=item_name,
            action=action
        )
        result = await process_item_event(event)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/register_face")
async def register_face(frame: UploadFile = File(...), name: str = Form(...)):
    """Register a new face"""
    global face_recognizer
    try:
        print(f"Attempting to register face for: {name}")
        
        contents = await frame.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            print("Error: Could not decode image")
            return {"status": "error", "message": "Invalid image"}
        
        print(f"Image decoded successfully: {img.shape}")
        
        # Detect faces using the FaceRecognizer's detection method
        detected_faces = face_recognizer.detect_faces_only(img)
        
        if len(detected_faces) == 0:
            print("No face detected in registration image")
            return {"status": "error", "message": "No face detected. Please position your face clearly in the camera."}
        
        print(f"Found {len(detected_faces)} face(s)")
        
        # Use the first detected face for registration
        face_location = detected_faces[0]['location']
        
        # Register the face using the FaceRecognizer
        success = face_recognizer.register_new_face(img, name, face_location)
        
        if success:
            # Add to database
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            
            # Check if name already exists
            cursor.execute("SELECT person_id FROM customers WHERE person_name = ?", (name,))
            existing = cursor.fetchone()
            
            if existing:
                person_id = existing[0]
                cursor.execute("""
                    UPDATE customers SET last_seen = CURRENT_TIMESTAMP 
                    WHERE person_id = ?
                """, (person_id,))
            else:
                # Get next person_id
                cursor.execute("SELECT MAX(person_id) FROM customers")
                result = cursor.fetchone()
                person_id = (result[0] + 1) if result[0] else 1
                
                cursor.execute("""
                    INSERT INTO customers (person_id, person_name, last_seen) 
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                """, (person_id, name))
            
            conn.commit()
            conn.close()
            
            print(f"✅ Face registered successfully for {name} (ID: {person_id})")
            
            # Create shopping session for newly registered customer
            await start_shopping_session(person_id, name)
            print(f"🛒 Shopping session created for newly registered customer: {name}")
            
            return {
                "status": "success", 
                "message": f"Face registered successfully for {name}",
                "person_id": person_id
            }
        else:
            return {"status": "error", "message": "Failed to register face with the recognition system."}
        
    except Exception as e:
        print(f"Registration error: {e}")
        import traceback
        traceback.print_exc()
        return {"status": "error", "message": str(e)}

@app.get("/bills")
async def get_all_bills():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT bill_id, person_id, person_name, bill_date, total_amount, status 
        FROM bills 
        ORDER BY bill_date DESC
    """)
    bills = cursor.fetchall()
    conn.close()
    
    return [
        {
            "bill_id": bill[0],
            "person_id": bill[1], 
            "person_name": bill[2],
            "bill_date": bill[3],
            "total_amount": bill[4],
            "status": bill[5]
        } 
        for bill in bills
    ]

@app.get("/bills/{bill_id}")
async def get_bill_details(bill_id: int):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Get bill info
    cursor.execute("""
        SELECT bill_id, person_id, person_name, bill_date, total_amount, status 
        FROM bills WHERE bill_id = ?
    """, (bill_id,))
    bill_result = cursor.fetchone()
    
    if not bill_result:
        conn.close()
        raise HTTPException(status_code=404, detail="Bill not found")
    
    # Get bill items
    cursor.execute("""
        SELECT item_name, quantity, unit_price, total_price 
        FROM bill_items WHERE bill_id = ?
    """, (bill_id,))
    items = cursor.fetchall()
    conn.close()
    
    return {
        "bill_id": bill_result[0],
        "person_id": bill_result[1],
        "person_name": bill_result[2], 
        "bill_date": bill_result[3],
        "total_amount": bill_result[4],
        "status": bill_result[5],
        "items": [
            {
                "item_name": item[0],
                "quantity": item[1],
                "unit_price": item[2], 
                "total_price": item[3]
            } 
            for item in items
        ]
    }

# New Dual-Camera Billing System Endpoints

@app.post("/billing/start_cameras")
async def start_billing_cameras():
    """Initialize billing camera system"""
    success = initialize_billing_cameras()
    return {
        "status": "success" if success else "partial",
        "face_cam_available": billing_face_cam is not None,
        "scan_cam_available": billing_scan_cam is not None,
        "message": "Billing cameras initialized" if success else "Some cameras unavailable"
    }

@app.post("/billing/stop_cameras")
async def stop_billing_cameras():
    """Release billing camera resources"""
    release_billing_cameras()
    global billing_mode
    billing_mode = {"enabled": False, "current_customer": None}
    return {"status": "success", "message": "Billing cameras released"}

@app.get("/billing/face_recognition")
async def billing_face_recognition():
    """Process face recognition at checkout"""
    result = await process_billing_face_recognition()
    return result

@app.get("/billing/item_scan")
async def billing_item_scan():
    """Scan items at checkout"""
    result = await process_billing_item_scan()
    return result

@app.post("/billing/confirm_item")
async def billing_confirm_item(item_data: dict):
    """Confirm scanned item and add to checkout"""
    item_name = item_data.get("item_name", "")
    if not item_name:
        return {"status": "error", "message": "Item name required"}
    
    result = await confirm_scanned_item(item_name)
    return result

@app.get("/billing/status")
async def billing_status():
    """Get current billing session status"""
    if not billing_mode["enabled"] or not billing_mode["current_customer"]:
        return {"status": "no_active_session", "customer": None}
    
    customer = billing_mode["current_customer"]
    
    # Get current billing session info
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("""SELECT items_scanned, total_amount, status FROM billing_sessions 
                         WHERE billing_id = ?""", (customer["billing_id"],))
        result = cursor.fetchone()
        
        if result:
            items_scanned, total_amount, status = result
            return {
                "status": "active_session",
                "customer": customer["person_name"],
                "billing_id": customer["billing_id"],
                "expected_items": customer["expected_items"],
                "items_scanned": items_scanned,
                "total_amount": total_amount,
                "billing_status": status,
                "progress": f"{items_scanned}/{customer['expected_items']} items",
                "ready_for_payment": items_scanned >= customer["expected_items"]
            }
        else:
            return {"status": "session_not_found", "customer": customer["person_name"]}
    finally:
        conn.close()

@app.get("/shopping/session/{person_id}")
async def get_shopping_session(person_id: int):
    """Get shopping session summary for a customer"""
    result = await get_shopping_session_summary(person_id)
    return result

@app.post("/shopping/session/start")
async def start_shopping_session_api(session_data: dict):
    """Start a new shopping session"""
    person_id = session_data.get("person_id")
    person_name = session_data.get("person_name")
    
    if not person_id:
        return {"status": "error", "message": "person_id required"}
    
    session_id = await start_shopping_session(person_id, person_name)
    return {
        "status": "success" if session_id else "error",
        "session_id": session_id,
        "person_id": person_id,
        "person_name": person_name
    }

@app.get("/billing/complete/{billing_id}")
async def complete_billing_session(billing_id: int):
    """Complete billing session and prepare for ERPNext/Razorpay integration"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        # Get billing session details
        cursor.execute("""SELECT bs.billing_id, bs.person_id, bs.person_name, bs.items_scanned, 
                                bs.total_amount, bs.session_id
                         FROM billing_sessions bs 
                         WHERE bs.billing_id = ?""", (billing_id,))
        billing_info = cursor.fetchone()
        
        if not billing_info:
            raise HTTPException(status_code=404, detail="Billing session not found")
        
        # Get scanned items
        cursor.execute("""SELECT item_name, brand, price, barcode, category 
                         FROM scanned_items WHERE billing_id = ?""", (billing_id,))
        items = cursor.fetchall()
        
        # Prepare data for ERPNext POS Invoice
        invoice_data = {
            "billing_id": billing_info[0],
            "customer": {
                "person_id": billing_info[1], 
                "person_name": billing_info[2]
            },
            "items": [
                {
                    "item_name": item[0],
                    "brand": item[1], 
                    "price": item[2],
                    "barcode": item[3],
                    "category": item[4],
                    "quantity": 1
                } for item in items
            ],
            "total_amount": billing_info[4],
            "items_count": billing_info[3],
            "ready_for_erpnext": True,
            "ready_for_razorpay": True
        }
        
        # Mark billing session as completed
        cursor.execute("""UPDATE billing_sessions 
                         SET status = 'completed', checkout_end = CURRENT_TIMESTAMP 
                         WHERE billing_id = ?""", (billing_id,))
        
        # Reset billing mode
        global billing_mode
        billing_mode = {"enabled": False, "current_customer": None}
        
        conn.commit()
        
        return {
            "status": "completed",
            "message": "Billing session completed - ready for payment",
            "invoice_data": invoice_data
        }
        
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

# Additional endpoints for frontend integration

@app.get("/")
async def serve_frontend():
    """Serve the main frontend application"""
    frontend_path = os.path.join(os.path.dirname(__file__), "frontend", "index.html")
    if os.path.exists(frontend_path):
        with open(frontend_path, 'r') as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>Frontend not found</h1>")

@app.get("/health")
async def health_check():
    """Health check endpoint for frontend"""
    return {"status": "online", "message": "System operational"}

@app.get("/activity/recent")
async def get_recent_activities():
    """Get recent system activities"""
    # For demo purposes, return some sample activities
    # In production, this would come from a logging system
    return [
        {"message": "Customer detected in entrance zone", "type": "info", "timestamp": "2024-01-01T10:00:00"},
        {"message": "Item picked up in shopping zone", "type": "success", "timestamp": "2024-01-01T10:01:00"},
        {"message": "Bill generated successfully", "type": "success", "timestamp": "2024-01-01T10:02:00"}
    ]

@app.get("/sales/today")
async def get_today_sales():
    """Get today's sales statistics"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        # Calculate today's sales from bills
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) as total
            FROM bills 
            WHERE DATE(bill_date) = DATE('now') AND status = 'paid'
        """)
        result = cursor.fetchone()
        return {"total": result[0] if result else 0}
    finally:
        conn.close()

@app.get("/items/tracked")
async def get_tracked_items_count():
    """Get count of currently tracked items"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM carts")
        result = cursor.fetchone()
        return {"count": result[0] if result else 0}
    finally:
        conn.close()

@app.get("/bills/current")
async def get_current_bills():
    """Get all current/pending bills"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT b.bill_id, b.person_id, b.person_name, b.total_amount, b.status,
                   GROUP_CONCAT(bi.item_name) as items
            FROM bills b
            LEFT JOIN bill_items bi ON b.bill_id = bi.bill_id
            WHERE b.status = 'pending'
            GROUP BY b.bill_id, b.person_id, b.person_name, b.total_amount, b.status
        """)
        bills = []
        for row in cursor.fetchall():
            items = row[5].split(',') if row[5] else []
            bills.append({
                "bill_id": row[0],
                "person_id": row[1],
                "person_name": row[2],
                "total_amount": row[3],
                "status": row[4],
                "items": [{"item_name": item} for item in items]
            })
        return bills
    finally:
        conn.close()

@app.post("/bill/generate")
async def generate_bill_api(payment_method: str = "Cash"):
    """Generate bill for current customer in billing zone and create ERPNext POS Invoice"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
        # Get the most recent billing session
        cursor.execute("""
            SELECT bs.billing_id, bs.person_id, bs.person_name, bs.total_amount, bs.status
            FROM billing_sessions bs
            WHERE bs.status = 'scanning'
            ORDER BY bs.checkout_start DESC
            LIMIT 1
        """)
        
        billing_session = cursor.fetchone()
        if not billing_session:
            return {"error": "No active billing session found"}
        
        billing_id, person_id, person_name, total_amount, status = billing_session
        
        # Get scanned items for this billing session
        cursor.execute("""
            SELECT item_name, price, barcode, category, COUNT(*) as quantity
            FROM scanned_items
            WHERE billing_id = ?
            GROUP BY item_name, price, barcode, category
        """, (billing_id,))
        
        scanned_items = []
        total_calculated = 0
        
        for row in cursor.fetchall():
            item_name, price, barcode, category, quantity = row
            item_total = price * quantity
            total_calculated += item_total
            
            scanned_items.append({
                "name": item_name,
                "price": price,
                "quantity": quantity,
                "barcode": barcode,
                "category": category,
                "total": item_total
            })
        
        # Update billing session with final amount
        cursor.execute("""
            UPDATE billing_sessions 
            SET total_amount = ?, status = 'completed', checkout_end = CURRENT_TIMESTAMP
            WHERE billing_id = ?
        """, (total_calculated, billing_id))
        
        # Create ERPNext invoice
        erpnext_result = None
        try:
            from erpnext_integration import create_retail_invoice
            
            erpnext_result = create_retail_invoice(
                customer_name=person_name or f"Customer-{person_id}",
                person_id=str(person_id),
                scanned_items=scanned_items,
                payment_method=payment_method
            )
            
            if erpnext_result:
                # Update billing session with ERPNext invoice ID
                cursor.execute("""
                    UPDATE billing_sessions 
                    SET erpnext_invoice_id = ?
                    WHERE billing_id = ?
                """, (erpnext_result['invoice_id'], billing_id))
                
                print(f"✅ ERPNext POS Invoice created: {erpnext_result['invoice_id']}")
            
        except ImportError:
            print("⚠️ ERPNext integration not available")
        except Exception as e:
            print(f"❌ ERPNext invoice creation failed: {e}")
        
        conn.commit()
        
        # Prepare response
        response = {
            "success": True,
            "bill_id": billing_id,
            "person_id": person_id,
            "person_name": person_name,
            "total_amount": total_calculated,
            "status": "completed",
            "items": scanned_items,
            "items_count": len(scanned_items),
            "timestamp": datetime.now().isoformat()
        }
        
        # Add ERPNext details if available
        if erpnext_result:
            response["erpnext"] = {
                "invoice_id": erpnext_result['invoice_id'],
                "customer_id": erpnext_result['customer'],
                "status": "submitted"
            }
        
        return response
        
    except Exception as e:
        conn.rollback()
        return {"error": f"Failed to generate bill: {str(e)}"}
    finally:
        conn.close()

@app.post("/bill/{bill_id}/pay")
async def process_payment_api(bill_id: int):
    """Process payment for a bill"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        # Update bill status to paid
        cursor.execute("UPDATE bills SET status = 'paid' WHERE bill_id = ?", (bill_id,))
        
        # Get person_id to clear their cart
        cursor.execute("SELECT person_id FROM bills WHERE bill_id = ?", (bill_id,))
        result = cursor.fetchone()
        
        if result:
            person_id = result[0]
            cursor.execute("DELETE FROM carts WHERE person_id = ?", (person_id,))
        
        conn.commit()
        return {"status": "success", "message": "Payment processed successfully"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

# Global camera system instance
camera_system = None

def get_camera_system():
    """Get or create camera system instance"""
    global camera_system
    if camera_system is None:
        try:
            from web_camera_integration import WebIntegratedRetailSystem
            camera_system = WebIntegratedRetailSystem()
            camera_system.start_system()
        except Exception as e:
            print(f"Failed to initialize camera system: {e}")
    return camera_system

@app.get("/camera/{zone}/frame")
async def get_camera_frame(zone: str):
    """Get current camera frame for a zone"""
    try:
        # Get camera system
        cam_system = get_camera_system()
        
        if cam_system and hasattr(cam_system, 'camera_streamer'):
            # Map zone to camera names
            camera_mapping = {
                "entrance": "entrance",
                "shopping": "shopping_1",  # Primary shopping camera
                "billing": "billing_face"   # Face recognition camera
            }
            
            camera_name = camera_mapping.get(zone, "entrance")
            frame_base64 = cam_system.camera_streamer.get_frame(camera_name)
            
            if frame_base64:
                # Extract base64 data and convert to bytes
                header, encoded = frame_base64.split(",", 1)
                data = base64.b64decode(encoded)
                return StreamingResponse(BytesIO(data), media_type="image/jpeg")
    
    except Exception as e:
        print(f"Camera frame error: {e}")
    
    # Fallback: create placeholder image
    import io
    from PIL import Image, ImageDraw, ImageFont
    
    # Create a placeholder image
    width, height = 640, 480
    image = Image.new('RGB', (width, height), color='lightgray')
    draw = ImageDraw.Draw(image)
    
    try:
        # Try to use a default font
        font = ImageFont.load_default()
    except:
        font = None
    
    # Draw zone name
    text = f"{zone.upper()} CAMERA FEED"
    if font:
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    else:
        text_width, text_height = 200, 20
    
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    draw.text((x, y), text, fill='black', font=font)
    
    # Convert to bytes
    img_buffer = io.BytesIO()
    image.save(img_buffer, format='JPEG')
    img_buffer.seek(0)
    
    return StreamingResponse(img_buffer, media_type="image/jpeg")

@app.get("/camera/{zone}/all_frames")
async def get_all_zone_frames(zone: str):
    """Get all camera frames for a zone"""
    try:
        cam_system = get_camera_system()
        
        if cam_system and hasattr(cam_system, 'camera_streamer'):
            frames = {}
            
            if zone == "shopping":
                # Return all shopping cameras
                for i in range(1, 5):
                    camera_name = f"shopping_{i}"
                    frame = cam_system.camera_streamer.get_frame(camera_name)
                    if frame:
                        frames[f"camera_{i}"] = frame
            
            elif zone == "billing":
                # Return both billing cameras
                frames["face_camera"] = cam_system.camera_streamer.get_frame("billing_face")
                frames["item_camera"] = cam_system.camera_streamer.get_frame("billing_item")
            
            elif zone == "entrance":
                # Return entrance camera
                frames["entrance_camera"] = cam_system.camera_streamer.get_frame("entrance")
            
            return frames
    
    except Exception as e:
        print(f"All frames error: {e}")
    
    return {"error": "No frames available"}

# Customer management endpoints
class CustomerCreate(BaseModel):
    person_name: str
    email: Optional[str] = None
    phone: Optional[str] = None

@app.post("/customers")
async def create_customer(customer: CustomerCreate):
    """Create a new customer"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO customers (person_name, last_seen) 
            VALUES (?, CURRENT_TIMESTAMP)
        """, (customer.person_name,))
        
        person_id = cursor.lastrowid
        conn.commit()
        
        return {
            "person_id": person_id,
            "person_name": customer.person_name,
            "email": customer.email,
            "phone": customer.phone,
            "status": "created"
        }
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/customers/{customer_id}")
async def get_customer_details(customer_id: int):
    """Get customer details"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT c.person_id, c.person_name, c.last_seen,
                   COUNT(cart.item_name) as cart_items,
                   COALESCE(SUM(ip.price), 0) as total_amount
            FROM customers c
            LEFT JOIN carts cart ON c.person_id = cart.person_id
            LEFT JOIN item_prices ip ON cart.item_name = ip.item_name
            WHERE c.person_id = ?
            GROUP BY c.person_id, c.person_name, c.last_seen
        """, (customer_id,))
        
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        return {
            "person_id": result[0],
            "person_name": result[1],
            "last_seen": result[2],
            "cart_items": result[3],
            "total_amount": result[4],
            "in_store": True  # You could track this based on recent activity
        }
    finally:
        conn.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
