#!/bin/bash

echo "Setting up Face Recognition System..."

# Create virtual environment
echo "Creating virtual environment..."
python -m venv venv
source venv/bin/activate

# Install basic requirements first
echo "Installing basic requirements..."
pip install --upgrade pip
pip install fastapi uvicorn sqlalchemy pydantic python-dotenv

# Try to install opencv-python
echo "Installing OpenCV..."
pip install opencv-python

# Try to install other requirements
echo "Installing remaining requirements..."
pip install pillow numpy python-multipart

echo "Setup complete!"
echo ""
echo "To run the application:"
echo "1. source venv/bin/activate"
echo "2. cd backend"
echo "3. python main_simple.py"
echo ""
echo "The API will be available at http://localhost:8000"