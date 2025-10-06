#!/usr/bin/env python3
"""
Quick IP Camera Connection Test
"""

import cv2
import requests
import time

def test_ip_camera(ip, username="admin", password="password", port=554):
    """Test different IP camera connection methods"""
    
    print(f"🎥 Testing IP Camera at {ip}")
    print("=" * 50)
    
    # Common RTSP URL formats to try
    rtsp_urls = [
        f"rtsp://{username}:{password}@{ip}:{port}/stream1",
        f"rtsp://{username}:{password}@{ip}:{port}/Streaming/Channels/101",
        f"rtsp://{username}:{password}@{ip}:{port}/cam/realmonitor?channel=1&subtype=0",
        f"rtsp://{username}:{password}@{ip}:{port}/onvif1",
        f"rtsp://{username}:{password}@{ip}:{port}/live",
        f"rtsp://{username}:{password}@{ip}:{port}/h264",
    ]
    
    # Test HTTP connection first
    print(f"1. Testing HTTP connection to {ip}...")
    try:
        response = requests.get(f"http://{ip}", timeout=5)
        print(f"   ✅ HTTP connection successful (Status: {response.status_code})")
    except Exception as e:
        print(f"   ❌ HTTP connection failed: {e}")
    
    # Test RTSP streams
    print(f"\n2. Testing RTSP streams...")
    for i, rtsp_url in enumerate(rtsp_urls, 1):
        print(f"   Trying format {i}: {rtsp_url}")
        
        try:
            cap = cv2.VideoCapture(rtsp_url)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    height, width = frame.shape[:2]
                    print(f"   ✅ SUCCESS! Resolution: {width}x{height}")
                    
                    # Save test frame
                    cv2.imwrite(f"test_frame_{ip.replace('.', '_')}.jpg", frame)
                    print(f"   📸 Test frame saved as test_frame_{ip.replace('.', '_')}.jpg")
                    
                    cap.release()
                    return rtsp_url
                else:
                    print(f"   ❌ Connected but cannot read frames")
            else:
                print(f"   ❌ Cannot connect to stream")
            cap.release()
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        time.sleep(1)  # Small delay between attempts
    
    print(f"\n❌ No working RTSP stream found for {ip}")
    return None

def test_with_preview(rtsp_url):
    """Test camera with live preview"""
    print(f"\n🎬 Testing live preview: {rtsp_url}")
    print("Press 'q' to quit preview")
    
    cap = cv2.VideoCapture(rtsp_url)
    if not cap.isOpened():
        print("❌ Cannot open stream for preview")
        return
    
    frame_count = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read frame")
                break
            
            frame_count += 1
            
            # Add overlay
            height, width = frame.shape[:2]
            cv2.putText(frame, f"IP Camera Test", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, f"Frame: {frame_count}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Resolution: {width}x{height}", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'q' to quit", (10, height-20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            
            cv2.imshow("IP Camera Test", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("\n⏸️ Preview stopped")
    finally:
        cap.release()
        cv2.destroyAllWindows()

def main():
    print("🏪 IP Camera Connection Tester")
    print("===============================")
    
    # Get camera details
    ip = input("Enter camera IP address: ").strip()
    username = input("Enter username (default: admin): ").strip() or "admin"
    password = input("Enter password: ").strip()
    
    if not ip:
        print("❌ IP address is required")
        return
    
    # Test connection
    working_url = test_ip_camera(ip, username, password)
    
    if working_url:
        print(f"\n🎉 Camera connection successful!")
        print(f"Working RTSP URL: {working_url}")
        
        # Ask for preview
        preview = input("\nWould you like to see live preview? (y/n): ").lower().strip()
        if preview == 'y':
            test_with_preview(working_url)
        
        print(f"\n📝 Configuration for camera_config.json:")
        print(f'"rtsp_url": "{working_url}",')
        print(f'"enabled": true,')
        print(f'"connection_type": "rtsp"')
    
    else:
        print(f"\n💡 Troubleshooting tips:")
        print("1. Verify camera IP address")
        print("2. Check username/password")
        print("3. Ensure camera is on same network")
        print("4. Try accessing camera web interface in browser")
        print("5. Check camera manual for correct RTSP URL format")

if __name__ == "__main__":
    main()