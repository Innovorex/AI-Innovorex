import cv2
import numpy as np
from ultralytics import YOLO
from collections import defaultdict, deque, Counter
import re
import csv
import os
from datetime import datetime

# Load YOLO models
# print("[INFO] Loading YOLO models...")
model = YOLO("./models/LP-detection.pt")
model2 = YOLO("./models/Charcter-LP.pt")
# print("[INFO] YOLO models loaded.")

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

def recognize_plate_api(frame):
    active_keys = set()
    results = model.predict(source=frame, conf=0.5)
    boxes = results[0].boxes
    crd = boxes.data
    height = boxes.xywh

    detected_plates = []

    for i in range(len(crd)):
        ht = int(height[i][3])
        c = int(crd[i][5])  # 0=single-line, 1=double-line

        xmin = int(crd[i][0])
        ymin = int(crd[i][1])
        xmax = int(crd[i][2])
        ymax = int(crd[i][3])

        lp_img = frame[ymin:ymax, xmin:xmax]
        if lp_img.size == 0:
            continue

        lp_img = cv2.resize(lp_img, (lp_img.shape[1]*2, lp_img.shape[0]*2))
        results2 = model2.predict(source=lp_img, conf=0.55)
        boxes2 = results2[0].boxes
        data2 = boxes2.data

        x_upper, x_lower = [], []
        label_upper, label_lower = [], []
        h = np.median(ht)

        for j in range(len(data2)):
            x1, y1, x2, y2, conf, label_id = data2[j][:6].tolist()
            x_center = int((x1 + x2) / 2)
            y_center = int((y1 + y2) / 2)
            if conf < 0.5:
                continue
            label_id = int(label_id)
            if c == 0:
                x_upper.append(x_center)
                label_upper.append(label_id)
            else:
                if y_center < (h * 0.6):
                    x_upper.append(x_center)
                    label_upper.append(label_id)
                else:
                    x_lower.append(x_center)
                    label_lower.append(label_id)

        if c == 0:
            sorted_labels = [label_upper[k] for k in np.argsort(x_upper)]
        else:
            sorted_labels = [label_upper[k] for k in np.argsort(x_upper)] + \
                            [label_lower[k] for k in np.argsort(x_lower)]

        plate_text_chars = [model2Labels.get(l, '') for l in sorted_labels]
        plate_text = ''.join(plate_text_chars)

        if plate_text:
            box_key = get_box_key(xmin, ymin, xmax, ymax)
            active_keys.add(box_key)
            plate_history[box_key].append(plate_text)
            most_common = Counter(plate_history[box_key]).most_common(1)
            stable_plate_text = most_common[0][0] if most_common else plate_text
            stable_plate_text = correct_plate_text(stable_plate_text)

            detected_plates.append({
                "plate_number": stable_plate_text,
                "bounding_box": [xmin, ymin, xmax, ymax]
            })
        else:
            # Even if text is empty, include box for debugging in frontend
            detected_plates.append({
                "plate_number": "",
                "bounding_box": [xmin, ymin, xmax, ymax]
            })

    return detected_plates
