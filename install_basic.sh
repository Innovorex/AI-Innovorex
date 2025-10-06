#!/bin/bash

echo "Installing basic requirements for Retail AI System..."
echo "This will install everything except face recognition"

# Install basic requirements
pip install -r requirements_basic.txt

echo ""
echo "Basic installation complete!"
echo ""
echo "To add face recognition later (requires cmake):"
echo "  sudo apt install cmake build-essential  # On Ubuntu/Debian"
echo "  pip install dlib face-recognition"
echo ""
echo "To test the system:"
echo "  python3 run_system.py"
echo ""
echo "The system will work without face recognition for:"
echo "  - Object detection and tracking"
echo "  - Action recognition training"  
echo "  - Shopping cart management"
echo "  - Basic billing"