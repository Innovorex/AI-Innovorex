#!/usr/bin/env python3
"""
Camera Mode Switcher for Retail AI Tracking System
Usage: python3 switch_camera_mode.py [webcam|cctv]
"""

import sys
import shutil
import os

def switch_mode(mode):
    """Switch between webcam and CCTV camera modes"""
    
    if mode not in ['webcam', 'cctv']:
        print("❌ Invalid mode. Use 'webcam' or 'cctv'")
        return False
    
    # Backup current config
    if os.path.exists('camera_config.json'):
        shutil.copy('camera_config.json', 'camera_config_backup.json')
        print("📝 Backed up current config to camera_config_backup.json")
    
    if mode == 'webcam':
        # Switch to webcam mode
        if os.path.exists('camera_config_webcam.json'):
            shutil.copy('camera_config_webcam.json', 'camera_config.json')
            print("📹 ✅ Switched to WEBCAM mode")
            print("   - Using laptop webcam for all zones")
            print("   - All cameras enabled for testing")
            print("   - Lower resolution for better performance")
        else:
            print("❌ Webcam config file not found!")
            return False
            
    elif mode == 'cctv':
        # Switch to CCTV mode  
        if os.path.exists('camera_config_backup.json'):
            shutil.copy('camera_config_backup.json', 'camera_config.json')
            print("🎥 ✅ Switched to CCTV mode")
            print("   - Using IP/RTSP cameras")
            print("   - Configure camera IPs in camera_config.json")
            print("   - Set enabled: true for cameras you want to use")
        else:
            print("⚠️  No CCTV backup found, using default CCTV config")
            # Create default CCTV config if no backup exists
            default_cctv = {
                "camera_setup": {
                    "entrance": {"enabled": False, "connection_type": "rtsp"},
                    "shopping": {
                        "camera_1": {"enabled": False, "connection_type": "rtsp"},
                        "camera_2": {"enabled": False, "connection_type": "rtsp"},
                        "camera_3": {"enabled": False, "connection_type": "rtsp"},
                        "camera_4": {"enabled": False, "connection_type": "rtsp"}
                    },
                    "billing": {
                        "face_camera": {"enabled": False, "connection_type": "rtsp"},
                        "item_camera": {"enabled": False, "connection_type": "rtsp"}
                    }
                }
            }
            import json
            with open('camera_config.json', 'w') as f:
                json.dump(default_cctv, f, indent=2)
    
    print(f"🔄 Restart the backend to apply changes: python3 backend.py")
    return True

def show_current_mode():
    """Show current camera mode"""
    try:
        import json
        with open('camera_config.json', 'r') as f:
            config = json.load(f)
            
        mode = config.get('mode', 'unknown')
        if mode == 'webcam':
            print("📹 Current mode: WEBCAM (testing)")
        elif 'rtsp' in str(config):
            print("🎥 Current mode: CCTV (production)")
        else:
            print("❓ Current mode: Unknown")
            
        # Show enabled cameras
        enabled_cameras = []
        setup = config.get('camera_setup', {})
        
        if setup.get('entrance', {}).get('enabled', False):
            enabled_cameras.append('Entrance')
            
        for cam_name, cam_config in setup.get('shopping', {}).items():
            if cam_config.get('enabled', False):
                enabled_cameras.append(f'Shopping {cam_name.split("_")[-1]}')
                
        for cam_name, cam_config in setup.get('billing', {}).items():
            if cam_config.get('enabled', False):
                enabled_cameras.append(f'Billing {cam_name}')
        
        if enabled_cameras:
            print(f"🟢 Enabled cameras: {', '.join(enabled_cameras)}")
        else:
            print("🔴 No cameras enabled")
            
    except Exception as e:
        print(f"❌ Error reading config: {e}")

if __name__ == "__main__":
    print("🎯 Retail AI Camera Mode Switcher")
    print("="*40)
    
    if len(sys.argv) < 2:
        print("📊 Current Status:")
        show_current_mode()
        print("\n💡 Usage:")
        print("  python3 switch_camera_mode.py webcam  # Use laptop webcam for testing")
        print("  python3 switch_camera_mode.py cctv    # Use IP/RTSP cameras for production")
        print("  python3 switch_camera_mode.py status  # Show current mode")
    else:
        mode = sys.argv[1].lower()
        if mode == 'status':
            show_current_mode()
        else:
            success = switch_mode(mode)
            if success:
                print(f"\n🎉 Mode switch completed!")
                show_current_mode()