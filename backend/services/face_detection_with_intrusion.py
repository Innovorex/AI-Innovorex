import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import cv2
import json
import time
import csv
import datetime
import numpy as np
from services.face_model import load_model
from services.camera_stream import CameraStream
from api.user_data import load_users_from_db
import datetime
from api.database import insert_user_pg

ACCESS_PATH = "data/access.json"

CAMERA_PATHS = [
    0,
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=1&subtype=0',
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=2&subtype=0',
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=3&subtype=0',
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=4&subtype=0',
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=5&subtype=0',
    'rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=6&subtype=0'
]

CAMERA_ID = 3

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def recognize(embedding, users, threshold=0.5):
    best_score = -1
    best_name = "Unknown"
    for name, emb_list in users.items():
        for emb in emb_list:
            score = cosine_similarity(embedding, np.array(emb))
            if score > best_score:
                best_score = score
                best_name = name
    return best_name if best_score > threshold else "Unknown"

def load_access():
    with open(ACCESS_PATH, 'r') as f:
        return json.load(f)

def check_access(name, cam_id, access_dict):
    return name in access_dict and cam_id in access_dict[name]

def save_logs_to_csv(logs, filename="./data/access_logs.csv"):
    os.makedirs("./data", exist_ok=True)
    header = ["name", "camera_id", "has_access", "time"]
    file_exists = os.path.isfile(filename)

    with open(filename, mode="a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=header)

        if not file_exists:
            writer.writeheader()

        for log in logs:
            writer.writerow(log)

def run_detection_with_return(camera_id=3, max_logs=10, timeout=20,show_gui=True):
    access_rights = load_access()
    users = load_users()
    model = load_model()
    try:
        stream = CameraStream(CAMERA_PATHS[camera_id]).start()
    except RuntimeError as e:
        print(str(e))
        return []

    print("[INFO] Access control started...")
    time.sleep(5)

    with_access_count = 0
    without_access_count = 0
    logs = []

    frame_count = 0
    disappear_tolerance_frames = 30  
    last_seen_frame = {}
    disappeared_users = set()

    while True:
        frame = stream.read()
        if frame is None:
            print("⚠️ No frame, retrying...")
            continue

        frame_count += 1
        boxes, embeddings = model.get_embedding(frame)
        current_time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        detected_names = set()

        for box, emb in zip(boxes, embeddings):
            users = load_users()
            name = recognize(emb, users)
            # print(f"[DEBUG] Detected: {name}")
            detected_names.add(name)

            x1, y1, x2, y2 = map(int, box)
            has_access = check_access(name, CAMERA_ID, access_rights)

            color = (0, 255, 0) if has_access else (0, 0, 255)
            label = name if name != "Unknown" else "Unknown"
            if not has_access and name != "Unknown":
                label += " ❌ No Access"

            # Reappearance Logging
            if name != "Unknown":
                reappeared = False

                if name in disappeared_users:
                    # Reappeared after disappearing
                    reappeared = True
                    disappeared_users.remove(name)
                elif name not in last_seen_frame:
                # First time seen
                    reappeared = True
                if reappeared:
                    logs.append({
                        "name": name,
                        "camera_id": CAMERA_ID,
                        "has_access": has_access,
                        "time": current_time_str
                    })
                    if has_access:
                        with_access_count += 1
                    else:
                        without_access_count += 1
                # Update last seen
                last_seen_frame[name] = frame_count


            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, label, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        # Update disappearance logic
        for name in list(last_seen_frame.keys()):
            if name not in detected_names:
                last_seen = last_seen_frame[name]
                if frame_count - last_seen >= disappear_tolerance_frames:
                    disappeared_users.add(name)
                    del last_seen_frame[name]  
        print(f"\r🟢 With Access: {with_access_count} | 🔴 Without Access: {without_access_count}", end='')

        if show_gui:
            cv2.imshow("Live Detection", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == 27 or key == ord('q'):
                break

    stream.stop()
    cv2.destroyAllWindows()
    if logs:
        save_logs_to_csv(logs)
    return logs


if __name__ == "__main__":
    run_detection_with_return()

