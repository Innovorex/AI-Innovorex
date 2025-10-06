#!/usr/bin/env python3

"""
Camera Test Script for Retail AI System
Tests camera access and helps troubleshoot camera issues
"""

import cv2
import os

def test_cameras():
    """Test all available cameras"""
    print("🔍 Testing camera access...")
    print("=" * 40)
    
    # Check video devices
    video_devices = []
    for i in range(10):
        device_path = f"/dev/video{i}"
        if os.path.exists(device_path):
            video_devices.append(device_path)
    
    print(f"Video devices found: {video_devices}")
    
    if not video_devices:
        print("❌ No video devices found")
        print("Solutions:")
        print("  - Connect USB webcam")
        print("  - Check if camera is built-in")
        print("  - Install camera drivers")
        return
    
    # Test each camera index
    working_cameras = []
    for i in range(5):
        print(f"\nTesting camera {i}...")
        cap = cv2.VideoCapture(i)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                height, width = frame.shape[:2]
                print(f"✅ Camera {i}: Working - Resolution: {width}x{height}")
                working_cameras.append(i)
            else:
                print(f"⚠️  Camera {i}: Opens but can't read frames")
        else:
            print(f"❌ Camera {i}: Cannot open")
        
        cap.release()
    
    print(f"\n🎯 Summary:")
    if working_cameras:
        print(f"✅ Working cameras: {working_cameras}")
        print(f"✅ Use camera {working_cameras[0]} for the system")
    else:
        print("❌ No working cameras found")
        print("\n🔧 Troubleshooting:")
        print("1. Check permissions:")
        print("   sudo chmod 666 /dev/video*")
        print("2. Add user to video group:")
        print("   sudo usermod -a -G video $USER")
        print("3. Restart or run: newgrp video")
        print("4. Check if other apps are using camera")

def test_camera_live(camera_id=0):
    """Test camera with live preview"""
    print(f"\n📹 Testing live camera {camera_id}...")
    print("Press 'q' to quit, 's' to save test image")
    
    cap = cv2.VideoCapture(camera_id)
    if not cap.isOpened():
        print(f"❌ Cannot open camera {camera_id}")
        return
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Cannot read from camera")
            break
        
        # Show frame info
        cv2.putText(frame, f"Camera {camera_id} - Press 'q' to quit", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        cv2.imshow('Camera Test', frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            cv2.imwrite('camera_test.jpg', frame)
            print("✅ Test image saved as camera_test.jpg")
    
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Camera test completed")

if __name__ == "__main__":
    test_cameras()
    
    # Ask if user wants live test
    response = input("\nWould you like to test live camera preview? (y/n): ").lower()
    if response == 'y':
        try:
            camera_id = int(input("Enter camera ID to test (0-4): "))
            test_camera_live(camera_id)
        except:
            test_camera_live(0)