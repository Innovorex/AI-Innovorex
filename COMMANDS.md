# Complete Command Reference for Zone-Based Retail AI System

## 🚀 **System Startup Commands**

### **Start Backend Only**
```bash
python3 backend.py
```
- Starts the FastAPI backend server on `http://127.0.0.1:8001`
- Database will be automatically created if it doesn't exist

### **Start Main System (Simple)**
```bash
python3 run_system.py
```
- Starts only the retail system (backend must be running separately)
- Best for debugging since you can see backend logs separately

### **Start Complete System (Automatic)**
```bash
python3 start_retail_system.py
```
- Automatically starts both backend and retail system
- Handles port conflicts and process management
- Best for normal use

### **Kill Existing Backend Processes**
```bash
pkill -f "python.*backend.py"
# or
ps aux | grep backend.py | grep -v grep | awk '{print $2}' | xargs kill
```

## 📹 **Video Training Workflow**

### **Step 1: Extract Frames from Video**
```bash
python3 extract_frames.py
```
**Interactive prompts will ask for:**
- Video file path: `/path/to/your/store_video.mp4`
- Output directory: `raw_frames` (or full path)

**Example with direct paths:**
```bash
# Edit extract_frames.py to set paths directly, then:
python3 extract_frames.py
```

### **Step 2: Annotate Actions in Video**
```bash
python3 annotate_actions.py --frames_dir raw_frames --annotations_file action_annotations.json
```

**Annotation Controls:**
- `n` - Next frame
- `p` - Previous frame  
- `s` - Mark START of action
- `e` - Mark END of action
- `1` - Label as "picking_up"
- `2` - Label as "putting_back"  
- `0` - Label as "none" (no action)
- `q` - Quit and save

**With custom directories:**
```bash
python3 annotate_actions.py --frames_dir /path/to/frames --annotations_file my_annotations.json
```

### **Step 3: Train Action Recognition Model**

**Train LSTM Model (Recommended)**
```bash
python3 train_action_model.py --model_type lstm --epochs 50 --batch_size 8 --annotations_file action_annotations.json --frames_dir raw_frames
```

**Train 3D CNN Model**
```bash
python3 train_action_model.py --model_type cnn3d --epochs 50 --batch_size 4 --annotations_file action_annotations.json --frames_dir raw_frames
```

**Custom Training Parameters**
```bash
python3 train_action_model.py \
  --model_type lstm \
  --epochs 100 \
  --batch_size 16 \
  --learning_rate 0.001 \
  --annotations_file action_annotations.json \
  --frames_dir raw_frames \
  --save_dir models
```

## 📊 **Adding More Training Data**

### **Add New Video to Existing Dataset**
```bash
# 1. Extract frames from new video to separate directory
mkdir raw_frames_video2
python3 extract_frames.py
# Enter: /path/to/video2.mp4
# Enter: raw_frames_video2

# 2. Annotate the new video
python3 annotate_actions.py --frames_dir raw_frames_video2 --annotations_file video2_annotations.json

# 3. Combine with existing annotations (manual JSON merge or retrain)
# Option A: Retrain with both datasets separately
# Option B: Copy frames and merge annotations manually
```

### **Merge Multiple Frame Directories**
```bash
# Create combined frames directory
mkdir combined_frames

# Copy all frames with unique names
cp raw_frames/* combined_frames/
cp raw_frames_video2/* combined_frames/

# Rename frames to avoid conflicts
cd combined_frames
for i in {0001..9999}; do
  if [ -f "frame_$i.jpg" ]; then
    mv "frame_$i.jpg" "frame_$(printf "%06d" $((i + 10000))).jpg"
  fi
done
```

### **Incremental Training (Continue from Previous Model)**
```bash
python3 train_action_model.py \
  --model_type lstm \
  --epochs 25 \
  --batch_size 8 \
  --annotations_file new_annotations.json \
  --frames_dir new_frames \
  --resume_from models/best_action_model.pth
```

## 🎯 **System Operation Commands**

### **Zone Controls (In Running System)**
- **`1`** - Switch to Entrance Zone
- **`2`** - Switch to Shopping Zone  
- **`3`** - Switch to Billing Zone
- **`q`** - Quit system
- **`i`** - Toggle instructions display
- **`d`** - Debug face database

### **Entrance Zone Controls**
- **`r`** - Start customer registration
- **`SPACEBAR`** - Enter name (after pressing r)
- **`ENTER`** - Confirm face registration

### **Billing Zone Controls**
- **`b`** - Generate bill for recognized customer
- **`p`** - Process payment and finalize

## 🗄️ **Database Management**

### **View Database Contents**
```bash
sqlite3 retail_tracking.db
```

**Common SQLite commands:**
```sql
-- List all tables
.tables

-- View customers
SELECT * FROM customers;

-- View current carts  
SELECT * FROM carts;

-- View bills
SELECT * FROM bills;

-- View bill items
SELECT * FROM bill_items;

-- Exit SQLite
.exit
```

### **Reset Database**
```bash
rm retail_tracking.db
python3 backend.py  # Will recreate empty database
```

### **Backup Database**
```bash
cp retail_tracking.db retail_tracking_backup_$(date +%Y%m%d_%H%M%S).db
```

## 🔍 **Debug and Testing Commands**

### **Test Face Detection**
```bash
# Create simple test script
cat > test_camera.py << 'EOF'
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print("Camera working")
    ret, frame = cap.read()
    print(f"Frame captured: {ret}, Shape: {frame.shape if ret else 'None'}")
else:
    print("Camera not working")
cap.release()
EOF

python3 test_camera.py
rm test_camera.py
```

### **Check System Status**
```bash
# Check if backend is running
curl http://127.0.0.1:8001/customers
# or
wget -qO- http://127.0.0.1:8001/customers

# Check Python packages
pip list | grep -E "(torch|cv2|ultralytics|fastapi|face-recognition)"

# Check GPU availability
python3 -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

### **View System Logs**
```bash
# Run with verbose output
python3 run_system.py 2>&1 | tee system.log

# Check backend logs
python3 backend.py 2>&1 | tee backend.log
```

## 📁 **File Management**

### **Clean Up Training Data**
```bash
# Remove all extracted frames
rm -rf raw_frames/*

# Remove training annotations  
rm action_annotations.json

# Remove old models
rm -rf models/*.pth

# Remove face database
rm face_database.pkl
rm -rf known_faces/*
```

### **Backup Important Files**
```bash
# Create backup directory
mkdir backup_$(date +%Y%m%d)

# Backup essential files
cp face_database.pkl backup_$(date +%Y%m%d)/
cp retail_tracking.db backup_$(date +%Y%m%d)/
cp action_annotations.json backup_$(date +%Y%m%d)/
cp -r models/ backup_$(date +%Y%m%d)/
cp -r known_faces/ backup_$(date +%Y%m%d)/
```

### **Check File Sizes**
```bash
# Check size of training data
du -sh raw_frames/
du -sh models/
du -sh known_faces/

# Check database size
ls -lh retail_tracking.db
ls -lh face_database.pkl
```

## ⚙️ **System Configuration**

### **Install Dependencies**

**Basic Installation (without face recognition):**
```bash
# Install basic requirements (recommended first)
pip install -r requirements_basic.txt
# or
./install_basic.sh
```

**Full Installation (with face recognition):**
```bash
# Install cmake first (Ubuntu/Debian)
sudo apt update
sudo apt install cmake build-essential

# Then install all requirements
pip install -r requirements.txt
```

**Update Dependencies:**
```bash
pip install --upgrade -r requirements_basic.txt
# or for full version:
pip install --upgrade -r requirements.txt
```

### **Check System Requirements**
```bash
# Check Python version
python3 --version

# Check available memory
free -h

# Check disk space  
df -h

# Check camera devices
ls /dev/video*
```

### **Performance Optimization**
```bash
# Use smaller batch size if out of memory
python3 train_action_model.py --batch_size 2 --model_type lstm

# Use CPU if GPU issues
python3 train_action_model.py --device cpu

# Reduce video resolution in extract_frames.py if needed
# Edit extract_frames.py and add: frame = cv2.resize(frame, (640, 480))
```

## 🚨 **Troubleshooting Commands**

### **Common Issues**

**Port already in use:**
```bash
sudo lsof -i :8001
sudo kill -9 $(sudo lsof -t -i:8001)
```

**Camera permission issues:**
```bash
sudo chmod 666 /dev/video0
# or add user to video group:
sudo usermod -a -G video $USER
# Then logout/login
```

**Missing packages:**
```bash
pip install torch torchvision torchaudio
pip install ultralytics
pip install face-recognition
pip install fastapi uvicorn
pip install opencv-python
pip install requests
```

**CUDA/GPU issues:**
```bash
# Check CUDA installation
nvcc --version
nvidia-smi

# Install CUDA-compatible PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## 📚 **Complete Workflow Example**

### **Full Setup from Scratch:**
```bash
# 1. Start backend
python3 backend.py &

# 2. Test system
python3 run_system.py
# Press '1', 'r', SPACEBAR, enter name, ENTER to register

# 3. Record and process training video
python3 extract_frames.py
# Enter video path and raw_frames directory

# 4. Annotate actions
python3 annotate_actions.py --frames_dir raw_frames --annotations_file action_annotations.json

# 5. Train model
python3 train_action_model.py --model_type lstm --epochs 50 --batch_size 8

# 6. Test trained system
python3 run_system.py
# Now has action recognition enabled
```

## 🎯 **Quick Reference**

**Daily Use:**
```bash
python3 start_retail_system.py  # Start everything
```

**Add Training Data:**
```bash
python3 extract_frames.py       # New video
python3 annotate_actions.py ... # Annotate
python3 train_action_model.py   # Retrain
```

**Maintenance:**
```bash
sqlite3 retail_tracking.db      # Check database
cp face_database.pkl backup/    # Backup faces
rm -rf raw_frames/*             # Clean frames
```

Save this file for easy reference to all system commands!