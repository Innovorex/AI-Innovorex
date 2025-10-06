# 🎥 Retail Store CCTV Camera Setup Guide

## 📋 Camera Layout for Your Retail Store

Based on your requirements, here's the complete camera setup:

### 🚪 **Entrance Zone (1 Camera)**
- **Purpose**: Face recognition and customer registration
- **Location**: Above or beside entrance door
- **Requirements**: Good lighting, face-level view
- **Camera Type**: USB webcam or IP camera

### 🛒 **Shopping Zone (4 Cameras)** 
- **Purpose**: Item tracking and customer monitoring
- **Layout**: 4 cameras covering all shopping areas
- **Positions**:
  - Camera 1: North area (near entrance)
  - Camera 2: South area (opposite wall)
  - Camera 3: East area (right side)
  - Camera 4: West area (left side)

### 💳 **Billing Zone (2 Cameras)**
- **Face Camera**: Customer identification at checkout
- **Item Camera**: Item scanning and verification
- **Location**: Both pointing at billing counter

---

## 🔧 **Step 1: Choose Your Camera Type**

### Option A: USB Cameras (Easiest)
```bash
# Connect USB cameras to available ports
# Cameras will appear as /dev/video0, /dev/video1, etc.

# Test camera detection:
python3 quick_camera_test.py
```

### Option B: IP Cameras (Professional)
- Connect cameras to your network
- Find camera IP addresses
- Configure RTSP/HTTP streams

---

## 🚀 **Step 2: Quick Setup**

### For USB Cameras:
1. **Connect cameras** to USB ports
2. **Run detection**:
   ```bash
   python3 quick_camera_test.py
   ```
3. **Test each camera** with live preview
4. **Configure zones** in camera_config.json

### For IP Cameras:
1. **Connect to network** and find IP addresses
2. **Edit camera_config.json** with IP details:
   ```json
   {
     "camera_setup": {
       "entrance": {
         "rtsp_url": "rtsp://admin:password@192.168.1.101:554/stream1",
         "connection_type": "rtsp",
         "enabled": true
       }
     }
   }
   ```
3. **Test connection**:
   ```bash
   python3 camera_setup.py
   ```

---

## 📱 **Step 3: Integration with Your Frontend**

Once cameras are working, your frontend will automatically show live feeds:

- **Entrance Zone**: Live face recognition feed
- **Shopping Zone**: 4-camera grid view
- **Billing Zone**: Dual camera checkout view

### Camera Endpoints:
- `http://localhost:8001/camera/entrance/stream`
- `http://localhost:8001/camera/shopping/1/stream`
- `http://localhost:8001/camera/shopping/2/stream`
- `http://localhost:8001/camera/shopping/3/stream`
- `http://localhost:8001/camera/shopping/4/stream`
- `http://localhost:8001/camera/billing/face/stream`
- `http://localhost:8001/camera/billing/item/stream`

---

## 🛒 **Step 4: Camera Placement Tips**

### Entrance Camera:
- Height: 6-8 feet
- Angle: Slight downward tilt
- Coverage: Face-level for entering customers
- Lighting: Ensure good lighting or use camera with night vision

### Shopping Cameras:
- Height: 8-10 feet (ceiling mount)
- Angle: 45-degree downward view
- Coverage: Overlap slightly to avoid blind spots
- Focus: Wide angle to cover shopping aisles

### Billing Cameras:
- **Face Camera**: Eye level with customer
- **Item Camera**: Top-down view of checkout area
- Distance: 3-6 feet from customer/items
- Lighting: Bright, even lighting for clear scanning

---

## 📊 **Step 5: Testing Your Setup**

### Complete System Test:
```bash
# 1. Test all cameras
python3 camera_setup.py

# 2. Start your backend with camera support
python3 backend.py

# 3. Open frontend and verify live feeds
# Go to: http://localhost:8001
```

### Expected Results:
- ✅ Entrance zone shows live face recognition
- ✅ Shopping zone shows 4-camera grid
- ✅ Billing zone shows dual camera view
- ✅ All feeds are smooth and clear

---

## 🔧 **Troubleshooting**

### No USB Cameras Detected:
```bash
# Check USB devices
lsusb

# Check video devices
ls /dev/video*

# Fix permissions
sudo chmod 666 /dev/video*

# Install camera drivers
sudo apt update
sudo apt install v4l-utils
```

### IP Camera Issues:
```bash
# Test RTSP stream
ffmpeg -i rtsp://admin:password@192.168.1.101:554/stream1 -t 10 test.mp4

# Check network connectivity
ping 192.168.1.101

# Verify camera credentials in web browser
http://192.168.1.101
```

### Poor Video Quality:
- Adjust camera resolution in config
- Improve lighting conditions
- Check network bandwidth for IP cameras
- Clean camera lenses

---

## 📈 **Next Steps**

1. **Physical Installation**: Mount cameras in optimal positions
2. **Network Setup**: Configure IP cameras on dedicated network
3. **Fine-tuning**: Adjust camera angles and settings
4. **Testing**: Verify face recognition and item tracking work
5. **Backup**: Set up recording/backup system

---

## 🎯 **Hardware Recommendations**

### USB Cameras:
- **Budget**: Logitech C920 (1080p, good for testing)
- **Professional**: Logitech Brio 4K (high quality)
- **Multiple**: USB 3.0 hub for connecting 4+ cameras

### IP Cameras:
- **Budget**: WYZE Cam v3 with RTSP firmware
- **Professional**: Hikvision DS-2CD2T85FWD-I5
- **PoE Switch**: For powering IP cameras

### Network Setup:
- **Router**: Dedicated network for cameras
- **PoE Switch**: Power over Ethernet for IP cameras
- **NVR**: Network Video Recorder for storage

---

Ready to connect your cameras? Run the commands above and your retail store CCTV system will be live! 🚀