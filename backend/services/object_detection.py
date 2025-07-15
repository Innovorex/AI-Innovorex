def detect_objects_openvino(frame, model):
    now = time.time()
    results = model.track(frame, persist=True, tracker="bytetrack.yaml", verbose=False)
    detected = []

    for r in results:
        if r.boxes is None or r.boxes.id is None:
            continue
        for box in r.boxes:
            cls_id = int(box.cls[0])
            track_id = int(box.id[0])
            conf = float(box.conf[0])
            label = r.names[cls_id]
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            detected.append({
                "track_id": track_id,
                "label": label,
                "confidence": conf,
                "box": [x1, y1, x2, y2]
            })
            # Optional: Draw for debug (not required for API)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"{label}#{track_id} ({conf:.2f})", (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    return detected