#!/usr/bin/env python3
"""
Quick Camera Detection and Test Script
Run this to quickly check what cameras are available
"""

import cv2
import os
import subprocess

def check_system_cameras():
    """Check system for available cameras"""
    print("🔍 Checking system for available cameras...\n")
    
    # Check for video devices
    video_devices = []
    for i in range(10):
        device_path = f"/dev/video{i}"
        if os.path.exists(device_path):
            video_devices.append(device_path)
    
    if video_devices:
        print(f"📹 Found video devices: {', '.join(video_devices)}")
    else:
        print("❌ No /dev/video* devices found")
    
    # Check USB devices
    try:
        result = subprocess.run(['lsusb'], capture_output=True, text=True)
        usb_lines = result.stdout.split('\n')
        camera_lines = [line for line in usb_lines if any(keyword in line.lower() for keyword in ['camera', 'webcam', 'video', 'imaging'])]
        
        if camera_lines:
            print(f"\n📱 USB camera devices found:")
            for line in camera_lines:
                print(f"  {line}")
        else:
            print("\n❌ No USB camera devices found")
    except:
        print("\n⚠️ Could not check USB devices")
    
    # Test OpenCV camera access
    print(f"\n🎥 Testing camera access with OpenCV...")
    working_cameras = []
    
    for i in range(5):
        try:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    height, width = frame.shape[:2]
                    working_cameras.append({
                        'index': i,
                        'resolution': f"{width}x{height}",
                        'channels': frame.shape[2] if len(frame.shape) > 2 else 1
                    })
                    print(f"  ✅ Camera {i}: Working - {width}x{height}")
                else:
                    print(f"  ❌ Camera {i}: Opens but cannot read frames")
                cap.release()
            else:
                print(f"  ❌ Camera {i}: Cannot open")
        except Exception as e:
            print(f"  ❌ Camera {i}: Error - {e}")
    
    return working_cameras

def test_camera_live(camera_index):
    """Test a camera with live preview"""
    print(f"\n🎬 Testing camera {camera_index} with live preview...")
    print("Press 'q' to quit, 's' to save snapshot")
    
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"❌ Cannot open camera {camera_index}")
        return False
    
    # Set camera properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    print("✅ Camera opened successfully")
    
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("❌ Failed to read frame")
                break
            
            frame_count += 1
            
            # Add overlay information
            height, width = frame.shape[:2]
            cv2.putText(frame, f"Camera {camera_index}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, f"Resolution: {width}x{height}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Frame: {frame_count}", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'q' to quit, 's' for snapshot", (10, height-20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            
            cv2.imshow(f"Camera {camera_index} Test", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                # Save snapshot
                filename = f"camera_{camera_index}_snapshot.jpg"
                cv2.imwrite(filename, frame)
                print(f"📸 Snapshot saved as {filename}")
    
    except KeyboardInterrupt:
        print("\n⏸️ Test interrupted by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("✅ Camera test completed")
    
    return True

def main():
    print("🏪 Quick Camera Detection for Retail Store")
    print("=" * 50)
    
    # Check available cameras
    working_cameras = check_system_cameras()
    
    if not working_cameras:
        print("\n❌ No working cameras found!")
        print("\n💡 Troubleshooting steps:")
        print("1. Connect USB cameras to available ports")
        print("2. Check camera permissions: sudo chmod 666 /dev/video*")
        print("3. Install camera drivers if needed")
        print("4. For IP cameras, ensure they're on the same network")
        return
    
    print(f"\n✅ Found {len(working_cameras)} working camera(s)")
    
    # Interactive testing
    while True:
        print(f"\nAvailable cameras:")
        for cam in working_cameras:
            print(f"  📹 Camera {cam['index']}: {cam['resolution']}")
        
        print(f"\nOptions:")
        print("1. Test a specific camera (live preview)")
        print("2. Test all cameras")
        print("3. Configure for retail zones")
        print("4. Exit")
        
        choice = input("Choose an option (1-4): ").strip()
        
        if choice == '1':
            try:
                cam_index = int(input("Enter camera index to test: "))
                if any(cam['index'] == cam_index for cam in working_cameras):
                    test_camera_live(cam_index)
                else:
                    print("❌ Camera not available")
            except ValueError:
                print("❌ Invalid camera index")
        
        elif choice == '2':
            for cam in working_cameras:
                print(f"\n🎬 Testing camera {cam['index']}...")
                test_camera_live(cam['index'])
                
                continue_test = input("Continue to next camera? (y/n): ").lower().strip()
                if continue_test != 'y':
                    break
        
        elif choice == '3':
            print("\n🏪 Retail Store Camera Zone Configuration:")
            print("Based on found cameras, here's a suggested setup:")
            
            if len(working_cameras) >= 1:
                print(f"📹 Entrance Camera: Camera {working_cameras[0]['index']} (Face Recognition)")
            
            if len(working_cameras) >= 2:
                shopping_cams = working_cameras[1:min(5, len(working_cameras))]
                print(f"🛒 Shopping Zone Cameras:")
                for i, cam in enumerate(shopping_cams, 1):
                    print(f"  📹 Shopping Camera {i}: Camera {cam['index']}")
            
            if len(working_cameras) >= 6:
                print(f"💳 Billing Zone Cameras:")
                print(f"  📹 Face Camera: Camera {working_cameras[-2]['index']}")
                print(f"  📹 Item Camera: Camera {working_cameras[-1]['index']}")
            
            print(f"\n💡 To configure these cameras:")
            print(f"1. Run: python3 camera_setup.py")
            print(f"2. Edit camera_config.json with the above camera indices")
            print(f"3. Set connection_type to 'usb' for USB cameras")
            print(f"4. Test the configuration")
        
        elif choice == '4':
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    main()