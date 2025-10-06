# Clean Zone-Based Retail AI System

## 📁 **Essential Files Only**

### **🚀 Main System Files**
- **`zone_based_retail_system.py`** - Main zone-based retail system with 3 zones
- **`run_system.py`** - Simple startup script for the system
- **`start_retail_system.py`** - Automatic startup (starts both backend and system)

### **🧠 Core Components**  
- **`backend.py`** - FastAPI backend with cart management and billing
- **`face_recognition_system.py`** - Face detection, recognition, and registration
- **`action_recognition_model.py`** - LSTM and CNN3D models for action recognition

### **🎬 Training Tools**
- **`extract_frames.py`** - Extract frames from training videos
- **`annotate_actions.py`** - Interactive tool to annotate pickup/putback actions  
- **`train_action_model.py`** - Train action recognition models

### **📊 Data & Models**
- **`yolov8n.pt`** - YOLO object detection model
- **`face_database.pkl`** - Registered customer faces database
- **`retail_tracking.db`** - SQLite database (carts, customers, bills)
- **`action_annotations.json`** - Annotated training data for actions
- **`models/`** - Directory for trained action recognition models
- **`known_faces/`** - Directory for face image references
- **`raw_frames/`** - Directory for extracted video frames

### **⚙️ Configuration**
- **`requirements.txt`** - Python dependencies
- **`ZONE_SYSTEM_README.md`** - Complete documentation

## 🎯 **Removed Files**
The following unnecessary files were removed:
- `enhanced_webcam_capture.py` (legacy system)
- `webcam_capture.py` (basic version)
- `README.md` (old documentation)  
- `commands.md`, `batch_extract_frames.py`, `merge_annotations.py` (utility files)
- `expanded_annotations.json`, `merged_annotations.json`, `train_annotations.json`, `val_annotations.json` (old training data)
- `test_face_recognition.py`, `test_face_detection.py` (debug files)
- `q/`, `__pycache__/` (temporary directories)

## 🚀 **How to Use Your Clean System**

### **1. Run the System**
```bash
python3 run_system.py
```

### **2. Train New Model**
```bash
# Extract frames from video
python3 extract_frames.py

# Annotate actions
python3 annotate_actions.py --frames_dir raw_frames --annotations_file action_annotations.json  

# Train model
python3 train_action_model.py --model_type lstm --epochs 50 --batch_size 8
```

### **3. Zone Controls**
- **Press '1'** - Entrance Zone (Customer Registration)
- **Press '2'** - Shopping Zone (Item Pickup Tracking)  
- **Press '3'** - Billing Zone (Item Verification & Payment)

Your system is now clean and focused only on the essential functionality!