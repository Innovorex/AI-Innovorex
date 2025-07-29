# Quick Start Guide

## Problem Fix for Python 3.13

The error you encountered is common with newer Python versions. Here are the solutions:

## Option 1: Use the Simple Version (Recommended for Testing)

```bash
cd backend
python main_simple.py
```

This version:
- Uses SQLite instead of PostgreSQL (no setup required)
- Uses OpenCV for basic face detection (no complex dependencies)
- All core functionality works

## Option 2: Install with Conda (Recommended for Production)

```bash
# Create conda environment
conda create -n facerecog python=3.10
conda activate facerecog

# Install PostgreSQL dependencies
conda install postgresql
conda install psycopg2

# Install other requirements
pip install -r requirements.txt

# Run the full version
python main.py
```

## Option 3: Use Docker (No Dependency Issues)

```bash
# Run with Docker
docker-compose up
```

## Option 4: Manual Setup

```bash
# Run the setup script
./setup.sh

# Then run the simple version
source venv/bin/activate
cd backend
python main_simple.py
```

## Frontend Setup (All Options)

```bash
cd frontend/face_recognition_app
flutter pub get
flutter run
```

## API Documentation

Once running, visit:
- API: http://localhost:6005
- API Docs: http://localhost:6005/docs
- Health Check: http://localhost:6005/health

## Test the System

1. **Register a User**: POST to `/users/register` with name and camera_path
2. **View Users**: GET `/users/`
3. **Run Recognition**: POST to `/recognition/recognize`
4. **View Reports**: GET `/recognition/reports`

The simple version creates demo data for testing without requiring actual DVR cameras.