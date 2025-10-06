#!/usr/bin/env python3
"""
Camera Access Test - Check what cameras are available
"""

import cv2
import os

def test_camera_access():
    print("🎥 Testing Camera Access")
    print("=" * 40)
    
    # Check /dev/video* devices
    video_devices = []
    for i in range(10):
        device_path = f"/dev/video{i}"
        if os.path.exists(device_path):
            video_devices.append(i)
    
    if video_devices:
        print(f"📹 Found video devices: {video_devices}")
    else:
        print("❌ No /dev/video* devices found")
    
    # Test OpenCV camera access
    print("\n🔍 Testing OpenCV camera indices:")
    working_cameras = []
    
    for i in range(5):
        try:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    height, width = frame.shape[:2]
                    print(f"✅ Camera {i}: Working - Resolution: {width}x{height}")
                    working_cameras.append(i)
                else:
                    print(f"❌ Camera {i}: Opens but no frame")
                cap.release()
            else:
                print(f"❌ Camera {i}: Cannot open")
        except Exception as e:
            print(f"❌ Camera {i}: Error - {e}")
    
    # Test different backends
    if not working_cameras:
        print("\n🔄 Testing different backends:")
        backends = [
            (cv2.CAP_V4L2, "V4L2"),
            (cv2.CAP_GSTREAMER, "GStreamer"), 
            (cv2.CAP_FFMPEG, "FFmpeg")
        ]
        
        for backend, name in backends:
            try:
                cap = cv2.VideoCapture(0, backend)
                if cap.isOpened():
                    ret, frame = cap.read()
                    if ret:
                        print(f"✅ {name} backend: Working")
                        working_cameras.append(f"backend_{name}")
                    cap.release()
                else:
                    print(f"❌ {name} backend: Failed")
            except:
                print(f"❌ {name} backend: Not available")
    
    # Summary
    print(f"\n📊 Summary:")
    print(f"   - Video devices found: {len(video_devices)}")
    print(f"   - Working cameras: {len(working_cameras)}")
    
    if working_cameras:
        print(f"✅ Recommended camera index: {working_cameras[0]}")
        return working_cameras[0]
    else:
        print("❌ No working cameras found")
        print("\n💡 Possible solutions:")
        print("   1. Connect a USB camera")
        print("   2. Enable USB forwarding if using remote access")
        print("   3. Install camera drivers: sudo apt install v4l-utils")
        print("   4. Fix permissions: sudo chmod 666 /dev/video*")
        return None

if __name__ == "__main__":
    working_camera = test_camera_access()
    
    if working_camera is not None:
        print(f"\n🎬 Testing live camera feed for 5 seconds...")
        try:
            cap = cv2.VideoCapture(working_camera if isinstance(working_camera, int) else 0)
            for _ in range(50):  # 5 seconds at ~10fps
                ret, frame = cap.read()
                if ret:
                    print("📸", end="", flush=True)
                else:
                    print("❌", end="", flush=True)
            cap.release()
            print(f"\n✅ Camera test completed!")
        except Exception as e:
            print(f"\n❌ Live test failed: {e}")