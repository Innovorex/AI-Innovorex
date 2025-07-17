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

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def recognize(embedding, users, threshold=0.5, return_score=False):
    best_score = -1
    best_name = "Unknown"
    for name, emb_list in users.items():
        for emb in emb_list:
            score = cosine_similarity(embedding, np.array(emb))
            if score > best_score:
                best_score = score
                best_name = name
    if return_score:
        return (best_name if best_score > threshold else "Unknown", float(best_score))
    else:
        return best_name if best_score > threshold else "Unknown"

def save_face_recognition_log(name, score, box, camera_id, timestamp, filename="data/face_recognition_logs.csv"):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    file_exists = os.path.isfile(filename)
    header = ["name", "score", "box", "camera_id", "timestamp"]
    with open(filename, mode="a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=header)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "name": name,
            "score": score,
            "box": str(box),
            "camera_id": camera_id,
            "timestamp": timestamp
        })