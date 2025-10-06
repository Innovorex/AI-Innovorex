#!/bin/bash

echo "🚀 Installing Face Recognition for Retail AI System"
echo "================================================="

# Function to check if command succeeded
check_success() {
    if [ $? -eq 0 ]; then
        echo "✅ $1 successful"
    else
        echo "❌ $1 failed"
        return 1
    fi
}

# Step 1: Update system packages
echo ""
echo "Step 1: Updating system packages..."
sudo apt update
check_success "System update"

# Step 2: Install system dependencies
echo ""
echo "Step 2: Installing system dependencies..."
sudo apt install -y cmake build-essential pkg-config libx11-dev libatlas-base-dev libgtk-3-dev libboost-python-dev libopenblas-dev liblapack-dev
check_success "System dependencies installation"

# Step 3: Upgrade pip and install wheel
echo ""
echo "Step 3: Upgrading pip and installing wheel..."
pip install --upgrade pip setuptools wheel
check_success "Pip upgrade"

# Step 4: Install cmake via pip (sometimes needed)
echo ""
echo "Step 4: Installing cmake via pip..."
pip install cmake
check_success "CMAKE installation"

# Step 5: Install dlib with verbose output
echo ""
echo "Step 5: Installing dlib (this may take a while)..."
export CMAKE_ARGS="-DDLIB_NO_GUI_SUPPORT=ON -DDLIB_USE_CUDA=OFF"
pip install dlib --verbose
check_success "dlib installation"

# Step 6: Install face-recognition
echo ""
echo "Step 6: Installing face-recognition..."
pip install face-recognition
check_success "face-recognition installation"

# Step 7: Test installation
echo ""
echo "Step 7: Testing installation..."
python3 -c "
try:
    import dlib
    import face_recognition
    print('✅ Face recognition successfully installed!')
    print(f'dlib version: {dlib.DLIB_VERSION}')
    print('✅ Ready to use face recognition features')
except ImportError as e:
    print(f'❌ Import error: {e}')
    exit(1)
"

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 INSTALLATION COMPLETE!"
    echo "You can now run the full system with face recognition:"
    echo "  python3 run_system.py"
    echo ""
else
    echo ""
    echo "❌ Installation failed. Try manual installation:"
    echo "  1. Check error messages above"
    echo "  2. Try alternative methods in COMMANDS.md"
    echo "  3. Consider using conda instead of pip"
fi