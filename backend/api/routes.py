from fastapi import APIRouter, HTTPException
# from api.user_data import load_users
from services.face_model import load_model
from services.license_plate import recognize_plate_api, model2, model2Labels
from services.face_register import register_user
from services.camera_stream import CameraStream
from services.face_detection_with_intrusion import run_detection_with_return,CAMERA_PATHS,load_access,check_access,recognize,save_logs_to_csv
from api.models import RegisterUserRequest
from api.database import insert_user_pg
from services.face_detection import recognize,save_face_recognition_log
from services.object_detection import detect_objects_openvino
from ultralytics import YOLO
import threading
import cv2
import time
import datetime
import base64
import re
import numpy as np
from fastapi.responses import JSONResponse
import csv
from fastapi import Request
from fastapi.responses import StreamingResponse
import queue
import asyncio
router = APIRouter()
# from services.license_plate import detect_plates_on_frame,CAMERA_PATHS
# Store camera streams in memory
last_logged_name = {} 
currently_present = {} 
CAMERA_STREAMS = {}
last_seen = {}  # Format: { (camera_id, name): last_seen_timestamp }
DISAPPEAR_SECONDS = 3


CAMERA_PATHS = [
    0,
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=1&subtype=0',
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=2&subtype=0',
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=3&subtype=0',
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=4&subtype=0',
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=5&subtype=0',
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=6&subtype=0'
]

@router.post("/User_Registration_From_Images", summary="Register New User via Uploaded Images")
async def user_registration_from_images(request: Request):
    data = await request.json()
    name = data["name"].strip().lower()
    user_id = f"user_{name}"   # Or generate UUID

    images = data["images"]  # list of base64 images

    # Check user exists
    conn = psycopg2.connect(dbname='your_db', user='your_user', password='your_password', host='localhost')
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM face_users WHERE user_id=%s", (user_id,))
    if cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(status_code=400, detail=f"User '{name}' already exists.")

    model = load_model()
    embeddings = []
    image_paths = []

    for idx, img_data in enumerate(images):
        if "," in img_data:
            _, encoded = img_data.split(",", 1)
        else:
            encoded = img_data
        img_bytes = base64.b64decode(encoded)
        nparr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        boxes, emb_batch = model.get_embedding(frame)
        if boxes and emb_batch:
            emb = emb_batch[0]
            embeddings.append(emb)
            img_path = f"static/known_faces/{name}_{idx}.jpg"
            os.makedirs("static/known_faces", exist_ok=True)
            cv2.imwrite(img_path, frame)
            image_paths.append(img_path)
        else:
            continue  # No face detected

    if embeddings and image_paths:
        insert_user_pg(name, user_id, image_paths, embeddings)
        return {"message": f"✅ {name} registered with {len(embeddings)} images."}
    else:
        raise HTTPException(status_code=400, detail="No faces detected in any images.")


# GET Endpoint to return list of registered users
@router.get("/All_Users", summary="List Registered Users",response_model=list[str])
def get_registered_users():
    users = load_users()
    return list(users.keys())

@router.post("/Face_Recognition_Detect", summary="Detect & Recognize Faces (logs each detection)")
async def face_recognition_detect(request: Request):
    try:
        data = await request.json()
        camera_id = int(data.get("camera_id", 0))
        if not (0 <= camera_id < len(CAMERA_PATHS)):
            raise HTTPException(status_code=400, detail=f"Invalid camera_id {camera_id}")

        # Get frame from webcam or RTSP
        if camera_id == 0:
            img_data = data.get("image")
            if not img_data:
                raise HTTPException(status_code=400, detail="Missing image data for webcam.")
            if "," in img_data:
                _, encoded = img_data.split(",", 1)
            else:
                encoded = img_data
            img_bytes = base64.b64decode(encoded)
            nparr = np.frombuffer(img_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        else:
            cam = cv2.VideoCapture(CAMERA_PATHS[camera_id], cv2.CAP_FFMPEG)
            ret, frame = False, None
            for _ in range(10):
                ret, frame = cam.read()
                if ret:
                    break
                time.sleep(0.3)
            cam.release()
            if not ret:
                raise HTTPException(status_code=400, detail="Could not capture frame from RTSP camera.")

        model = load_model()
        users = load_users_from_db()
        boxes, embeddings = model.get_embedding(frame)
        faces = []
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        now_ts = time.time()

        for box, emb in zip(boxes, embeddings):
            name, score = recognize(emb, users, return_score=True)
            x1, y1, x2, y2 = map(int, box)
            faces.append({
                "name": name,
                "box": [x1, y1, x2, y2],
                "score": score
            })

            # --- Disappear/Reappear Logging ---
            key = (camera_id, name)
            should_log = False
            if name != "Unknown":
                last = last_seen.get(key)
                if last is None or (now_ts - last > DISAPPEAR_SECONDS):
                    should_log = True
                last_seen[key] = now_ts  # Update last seen always
            if should_log:
                save_face_recognition_log(name, score, [x1, y1, x2, y2], camera_id, current_time)

        return JSONResponse(content={
            "camera_id": camera_id,
            "faces": faces
        })
    except Exception as e:
        print("Face_Recognition_Detect error:", e)
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/Face_Recognition_logs", summary="Fetch Face Logs")
def get_logs():
    logs = []
    filename = "./data/face_recognition_logs.csv"
    if not os.path.exists(filename):
        return JSONResponse(status_code=404, content={"message": "Log file not found."})
    try:
        with open(filename, mode="r") as file:
            reader = csv.DictReader(file)
            for row in reader:
                logs.append({
                    "name": row.get("name", ""),           # <-- must match header
                    "camera_id": row.get("camera_id", ""), # <-- must match header
                    "timestamp": row.get("timestamp", "")  # <-- must match header
                })
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": f"Error reading log file: {e}"})
    return {"logs": logs}


@router.post("/Face_Recognition_From_Image_with_intrusion", summary="Run Face Recognition on Uploaded Image")
async def face_recognition_from_image(request: Request):
    try:
        data = await request.json()
        print("DEBUG: received data:", data)
        camera_id = int(data.get("camera_id", 0))
        if not (0 <= camera_id < len(CAMERA_PATHS)):
            raise HTTPException(status_code=400, detail=f"Invalid camera_id {camera_id}")

        if camera_id == 0:
            img_data = data.get("image")
            if not img_data:
                raise HTTPException(status_code=400, detail="Missing image data for webcam.")
            if "," in img_data:
                _, encoded = img_data.split(",", 1)
            else:
                encoded = img_data
            img_bytes = base64.b64decode(encoded)
            nparr = np.frombuffer(img_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        else:
            cam = cv2.VideoCapture(CAMERA_PATHS[camera_id])
            ret, frame = False, None
            for _ in range(10):
                ret, frame = cam.read()
                if ret:
                    break
                time.sleep(0.3)
            cam.release()
            if not ret:
                raise HTTPException(status_code=400, detail="Could not capture frame from RTSP camera.")

        # --- Main logic ---
        users = load_users()
        model = load_model()
        access_dict = load_access()
        logs = []
        detected = []
        readable_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        boxes, embeddings = model.get_embedding(frame)
        detected_name = "Unknown"
        has_access = False
        if embeddings:
            emb = embeddings[0]
            box = boxes[0]
            detected_name = recognize(emb, users)
            has_access = False if detected_name == "Unknown" else check_access(detected_name, camera_id, access_dict)
            x1, y1, x2, y2 = map(int, box)
            detected.append({
                "name": detected_name,
                "box": [x1, y1, x2, y2],
                "has_access": has_access
            })

            prev_name = last_logged_name.get(camera_id)
            if detected_name != prev_name:
                logs.append({
                    "name": detected_name,
                    "camera_id": camera_id,
                    "has_access": has_access,
                    "time": readable_time
                })
                last_logged_name[camera_id] = detected_name
        else:
            last_logged_name[camera_id] = None

        if logs:
            save_logs_to_csv(logs)

        return JSONResponse(content={
            "camera_id": camera_id,
            "detections": detected,
            "timestamp": readable_time
        })
    except Exception as e:
        print("Face_Recognition_From_Image error:", e)
        raise HTTPException(status_code=400, detail=str(e))




@router.get("/Face_Recognition_logs_with_intrusion",summary="Fetch Face Logs")
def get_logs():
    logs = []
    try:
        with open("./data/access_logs.csv", mode="r") as file:
            reader = csv.DictReader(file)
            for row in reader:
                logs.append({
                    "name": row["name"],
                    "camera_id": int(row["camera_id"]),
                    "has_access": row["has_access"].lower() == "true",
                    "time": row["time"]
                })
    except FileNotFoundError:
        return JSONResponse(status_code=404, content={"message": "Log file not found."})
    
    return {"logs": logs}

@router.post("/LP_Detection_From_Image", summary="Detect License Plate from Uploaded Image")
async def lp_detection_from_image(request: Request):
    try:
        data = await request.json()
        img_data = data["image"]
        camera_id = data.get("camera_id", 0)
        if "," in img_data:
            _, encoded = img_data.split(",", 1)
        else:
            encoded = img_data

        img_bytes = base64.b64decode(encoded)
        nparr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if frame is None:
            return JSONResponse(content={"camera_id": camera_id, "plates": []})

        plates = recognize_plate_api(frame)

        return JSONResponse(content={
            "camera_id": camera_id,
            "plates": plates,
        })
    except Exception as e:
        print("[ERROR] Exception in LP Detection API:", e)
        raise HTTPException(status_code=400, detail=str(e))



@router.get("/lp-logs")
def get_lp_logs():
    logs = []
    try:
        with open(LOG_PATH, newline='') as f:
            reader = csv.DictReader(f)
            logs = list(reader)
    except FileNotFoundError:
        return {"logs": [], "message": "No logs found yet."}
    return {"logs": logs}


model = YOLO("yolov8n.pt")  # Use your .pt path

@router.post("/Object_Detection_From_Image", summary="Run Object Detection on Uploaded Image")
async def object_detection_from_image(request: Request):
    try:
        data = await request.json()
        img_data = data["image"]

        # Extract base64 part if data URL
        if "," in img_data:
            _, encoded = img_data.split(",", 1)
        else:
            encoded = img_data

        img_bytes = base64.b64decode(encoded)
        nparr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        results = model.predict(source=frame, conf=0.5)
        boxes = results[0].boxes.data.cpu().numpy()
        names = results[0].names  # class idx -> label

        detections = []
        for xmin, ymin, xmax, ymax, conf, cls_id in boxes:
            label = names[int(cls_id)]
            detections.append({
                "label": label,
                "confidence": float(conf),
                "box": [int(xmin), int(ymin), int(xmax), int(ymax)],
            })

        return JSONResponse(content={"detections": detections})

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))