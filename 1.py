import cv2
url = 'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=3&subtype=0'
cap = cv2.VideoCapture(url)
ret, frame = cap.read()
print("Success?", ret)
cap.release()