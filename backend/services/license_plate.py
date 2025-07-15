import cv2
import numpy as np
from ultralytics import YOLO
from collections import defaultdict, deque, Counter
import re
import csv
import os
from datetime import datetime

# Load YOLO models
print("[INFO] Loading YOLO models...")
model = YOLO("./models/LP-detection.pt")
model2 = YOLO("./models/Charcter-LP.pt")
print("[INFO] YOLO models loaded.")

model2Labels = {
    0: '0', 1: '1', 2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7', 8: '8', 9: '9',
    10: 'A', 11: 'B', 12: 'C', 13: 'D', 14: 'E', 15: 'F', 16: 'G', 17: 'H', 18: 'I',
    19: 'J', 20: 'K', 21: 'L', 22: 'M', 23: 'N', 24: 'O', 25: 'P', 26: 'Q', 27: 'R',
    28: 'S', 29: 'T', 30: 'U', 31: 'V', 32: 'W', 33: 'X', 34: 'Y', 35: 'Z'
}

CAMERA_PATHS = [
    0,
    'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=1&subtype=0',
    'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=2&subtype=0',
    'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=3&subtype=0',
    'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=4&subtype=0',
    'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=5&subtype=0',
    'rtsp://admin:Cctv@007@192.168.1.2:554/cam/realmonitor?channel=6&subtype=0'
]

plate_history = defaultdict(lambda: deque(maxlen=10))
LOG_PATH = "data/lp_logs.csv"
os.makedirs("data", exist_ok=True)

def correct_plate_text(text):
    match = re.match(r'^([A-Z0-9]{2})(\d{2})([A-Z0-9]{2})(\d{4})$', text)
    if not match:
        return text
    state, rto, series, number = match.groups()
    corrections = {'0': 'Q', '5': 'S', '2': 'S'}
    fix = lambda t: ''.join([corrections.get(c, c) for c in t])
    return f"{fix(state)}{rto}{fix(series)}{number}"

def get_box_key(xmin, ymin, xmax, ymax, precision=30):
    cx = int((xmin + xmax) / 2 // precision)
    cy = int((ymin + ymax) / 2 // precision)
    return (cx, cy)

def log_plate(plate_text, cam_id):
    with open(LOG_PATH, "a", newline="") as f:
        writer = csv.writer(f)
        if f.tell() == 0:
            writer.writerow(["plate", "camera_id", "timestamp"])
        writer.writerow([plate_text, cam_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S")])

def detect_plates_on_frame(frame, cam_id):
    # run YOLO on frame
    print(f"[INFO] Running YOLO detection on frame. Frame shape: {frame.shape}")
    results = model.predict(source=frame, conf=0.5)
    print(f"[INFO] YOLO results: {results}")
    boxes = results[0].boxes.data.cpu().numpy()
    print(f"[INFO] Detected {len(boxes)} boxes: {boxes}")

    detected_plates = []
    active_keys = set()

    for xmin, ymin, xmax, ymax, conf, label in boxes:
        xmin, ymin, xmax, ymax = map(int, [xmin, ymin, xmax, ymax])
        lp_img = frame[ymin:ymax, xmin:xmax]

        if lp_img.size == 0:
            continue

        lp_img = cv2.resize(lp_img, (lp_img.shape[1] * 2, lp_img.shape[0] * 2))
        results2 = model2.predict(source=lp_img, conf=0.5)
        data2 = results2[0].boxes.data.cpu().numpy()

        x_upper, x_lower, label_upper, label_lower = [], [], [], []
        h = ymax - ymin

        for x1, y1, x2, y2, c2, lid in data2:
            xc, yc = (x1 + x2) / 2, (y1 + y2) / 2
            if yc < h * 0.6:
                x_upper.append(xc)
                label_upper.append(int(lid))
            else:
                x_lower.append(xc)
                label_lower.append(int(lid))

        if int(label) == 0:  # single-line
            sorted_ids = [label_upper[k] for k in np.argsort(x_upper)]
        else:
            sorted_ids = [label_upper[k] for k in np.argsort(x_upper)] + \
                         [label_lower[k] for k in np.argsort(x_lower)]

        plate_text = ''.join(model2Labels.get(l, '') for l in sorted_ids)
        corrected_text = correct_plate_text(plate_text)

        if corrected_text:
            key = get_box_key(xmin, ymin, xmax, ymax)
            active_keys.add(key)
            plate_history[key].append(corrected_text)
            most_common = Counter(plate_history[key]).most_common(1)[0][0]
            
            log_plate(most_common, cam_id)
            
            # Draw box and text
            cv2.rectangle(frame, (xmin, ymin), (xmax, ymax), (0, 255, 0), 2)
            cv2.putText(frame, most_common, (xmin, ymin - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            
            detected_plates.append({
                "plate_number": most_common,
                "bounding_box": [xmin, ymin, xmax, ymax]
            })

    return frame, detected_plates