# Face Recognition Installation Guide

## 🚀 **Quick Installation**

### **Method 1: Automated Script (Recommended)**
```bash
./install_face_recognition.sh
```

### **Method 2: Manual Step-by-Step**
```bash
# 1. Install system dependencies
sudo apt update
sudo apt install -y cmake build-essential pkg-config libx11-dev libatlas-base-dev libgtk-3-dev libboost-python-dev

# 2. Install Python packages
pip install --upgrade pip setuptools wheel
pip install cmake
pip install dlib --verbose
pip install face-recognition
```

### **Method 3: Using Conda (Alternative)**
```bash
conda install -c conda-forge dlib
pip install face-recognition
```

## 🔧 **Troubleshooting Common Issues**

### **Issue 1: "CMake is not installed"**
```bash
# Check if cmake is installed
which cmake
cmake --version

# If not found, install it:
sudo apt install cmake
# or
pip install cmake
```

### **Issue 2: "No module named '_dlib_pybind11'"**
```bash
# Reinstall dlib with specific flags
pip uninstall dlib
export CMAKE_ARGS="-DDLIB_NO_GUI_SUPPORT=ON"
pip install dlib --no-cache-dir --verbose
```

### **Issue 3: "Microsoft Visual C++ 14.0 is required" (Windows)**
```bash
# Install Visual Studio Build Tools or use conda:
conda install -c conda-forge dlib
```

### **Issue 4: Memory issues during compilation**
```bash
# Add swap space (Linux)
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Then try installation again
pip install dlib
```

### **Issue 5: "Failed building wheel for dlib"**
```bash
# Try installing without wheel
pip install dlib --no-binary :all:

# Or use pre-compiled version
pip install --upgrade setuptools
pip install dlib --verbose
```

## ✅ **Verify Installation**

### **Test Script**
```bash
python3 -c "
import dlib
import face_recognition
import cv2
print('✅ All packages imported successfully')
print(f'dlib version: {dlib.DLIB_VERSION}')
print(f'OpenCV version: {cv2.__version__}')
"
```

### **Test Face Detection**
```bash
python3 -c "
import face_recognition
import numpy as np

# Create test image
test_image = np.zeros((100, 100, 3), dtype=np.uint8)
face_locations = face_recognition.face_locations(test_image)
print(f'Face detection test: Found {len(face_locations)} faces (expected: 0)')
print('✅ Face recognition is working!')
"
```

## 🐳 **Docker Alternative (Advanced)**

If installation keeps failing, use Docker:

```bash
# Create Dockerfile
cat > Dockerfile << 'EOF'
FROM python:3.10-slim

RUN apt-get update && apt-get install -y \
    cmake \
    build-essential \
    pkg-config \
    libx11-dev \
    libatlas-base-dev \
    libgtk-3-dev \
    libboost-python-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip install dlib face-recognition

WORKDIR /app
COPY . .

CMD ["python3", "run_system.py"]
EOF

# Build and run
docker build -t retail-ai .
docker run -it --device=/dev/video0 retail-ai
```

## 📋 **System Requirements**

### **Minimum Requirements**
- **RAM**: 4GB+ (8GB recommended for compilation)
- **CPU**: Multi-core processor
- **OS**: Ubuntu 18.04+ / Debian 9+ / CentOS 7+

### **Recommended**
- **RAM**: 8GB+ 
- **GPU**: CUDA-compatible (optional, for faster processing)
- **Storage**: 2GB free space for compilation

## 🎯 **Platform-Specific Instructions**

### **Ubuntu/Debian**
```bash
sudo apt update
sudo apt install cmake build-essential libopenblas-dev liblapack-dev
pip install dlib face-recognition
```

### **CentOS/RHEL**
```bash
sudo yum groupinstall "Development Tools"
sudo yum install cmake openblas-devel lapack-devel
pip install dlib face-recognition
```

### **macOS**
```bash
brew install cmake
pip install dlib face-recognition
```

### **Windows**
```bash
# Use conda (recommended)
conda install -c conda-forge dlib
pip install face-recognition

# Or install Visual Studio Build Tools first
```

## 🚨 **If All Else Fails**

### **Use System Without Face Recognition**
```bash
# Install basic version
pip install -r requirements_basic.txt

# Run system (will show "Face recognition not available")
python3 run_system.py
```

### **Cloud Alternatives**
- Use Google Colab for training models
- Deploy on cloud instances with pre-installed packages
- Use Docker containers with pre-built images

## 📞 **Getting Help**

1. **Check Error Messages**: Look for specific error keywords
2. **System Info**: Run `uname -a` and `python3 --version`
3. **Available Memory**: Run `free -h`
4. **CMake Version**: Run `cmake --version`
5. **Compiler**: Run `gcc --version`

Most dlib installation issues are due to:
- Missing cmake
- Insufficient memory during compilation  
- Missing system development packages
- Incompatible Python version

The automated script should handle most cases, but manual installation may be needed for specific systems.