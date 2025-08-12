# from onvif import ONVIFCamera
 
# # Replace with your DVR's IP, port, and credentials
# ip = '192.168.29.248'      # DVR IP address
# port = 80                 # Usually 80 for ONVIF
# username = 'admin'        # Your DVR username
# password = 'Cctv@007' # Your DVR password
 
# # Connect to the DVR
# mycam = ONVIFCamera(ip, port, username, password)
 
# # Create device service
# device = mycam.create_devicemgmt_service()
 
# # Get device information
# info = device.GetDeviceInformation()
# print("Device Info:")
# print(f"Manufacturer: {info.Manufacturer}")
# print(f"Model: {info.Model}")
# print(f"Firmware: {info.FirmwareVersion}")
# print(f"Serial Number: {info.SerialNumber}")

# -------------------
import cv2

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        print("Can't receive frame (stream end?). Exiting ...")
        break
    cv2.imshow('Webcam Stream', frame)
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

