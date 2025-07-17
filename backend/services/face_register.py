import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import cv2
import json
import numpy as np
import time
# from FastAPI import FastAPI, APIRouter
# from imutils.video import VideoStream
from services.face_model import load_model
from api.user_data import load_users_from_db
from api.database import insert_user_pg

os.makedirs("static/known_faces", exist_ok=True)

def register_user(name, num_images=5, camera_index=0,show_gui=True):
    CAMERA_PATHS = [
        0,
        'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=1&subtype=0',
        'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=2&subtype=0',
        'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=3&subtype=0',
        'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=4&subtype=0',
        'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=5&subtype=0',
        'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=6&subtype=0'
    ]

    cam_src = CAMERA_PATHS[camera_index]
    print(f"📸 Starting registration for '{name}' using camera {camera_index}: {cam_src}")

    cam =  cv2.VideoCapture(cam_src)
    time.sleep(10)
    
    if not cam.isOpened():
        print("❌ Failed to open camera stream")
        return

    model = load_model()
    temp_users = load_users()

    embeddings = []
    captured = 0
    print("➡️  Press SPACE to capture, ESC to cancel.")

    while captured < num_images:
        for _ in range(50):
            ret, frame = cam.read()
            if ret:
                break
            time.sleep(0.1)
        if not ret:
            print("❌ Unable to fetch frame from camera")
            return

        if show_gui:
            display = frame.copy()
            cv2.putText(display, f"Captured: {captured}/{num_images}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            cv2.imshow("Register", display)

            key = cv2.waitKey(1)
            if key == 27:
                print("❌ Cancelled.")
                break
            elif key != 32:
                continue  # Skip if not SPACE key
        else:
            # Auto-capture without GUI
            time.sleep(0.5)  # simulate delay
            key = 32  # auto capture

        if key == 32:
            boxes, emb_batch = model.get_embedding(frame)
            if boxes and emb_batch:
                emb = emb_batch[0]
                embeddings.append(emb)
                cv2.imwrite(f"static/known_faces/{name}_{captured}.jpg", frame)
                print(f"✅ Captured image {captured+1}")
                captured += 1
            else:
                print("⚠️ No face detected.")

    cam.release()
    if show_gui:
        cv2.destroyAllWindows()

    if embeddings and len(embeddings) == 5:
        image_paths = [f"static/known_faces/{name}_{i}.jpg" for i in range(5)]
        insert_user_pg(name, user_id, image_paths, embeddings)
        print(f"✅ {name} registered in PostgreSQL with 5 images.")
