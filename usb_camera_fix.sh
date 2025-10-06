#!/bin/bash

echo "🔧 USB Camera Troubleshooting Script"
echo "======================================"

echo "1. Checking current USB devices..."
lsusb
echo ""

echo "2. Checking for video devices..."
ls /dev/video* 2>/dev/null || echo "❌ No video devices found"
echo ""

echo "3. Checking loaded video modules..."
lsmod | grep -i video || echo "❌ No video modules loaded"
lsmod | grep -i uvc || echo "❌ No UVC (USB Video Class) drivers loaded"
echo ""

echo "4. Installing USB camera drivers..."
echo "Run these commands manually with sudo:"
echo "sudo apt update"
echo "sudo apt install v4l-utils"
echo "sudo modprobe uvcvideo"
echo "sudo modprobe videobuf2_core"
echo ""

echo "5. USB Camera Connection Steps:"
echo "   a) Unplug your USB camera"
echo "   b) Wait 5 seconds"
echo "   c) Plug camera into a different USB port"
echo "   d) Run: lsusb (should show camera device)"
echo "   e) Run: ls /dev/video* (should show video devices)"
echo ""

echo "6. If camera still not detected:"
echo "   - Try a different USB cable"
echo "   - Test camera on another computer"
echo "   - Check if camera needs external power"
echo "   - Verify camera is USB Video Class (UVC) compatible"
echo ""

echo "7. Once camera is detected, test with:"
echo "   python3 quick_camera_test.py"
echo ""

echo "💡 For now, let's set up your IP cameras first!"
echo "   They will work immediately once configured."