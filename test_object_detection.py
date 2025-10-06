#!/usr/bin/env python3
import cv2
from ultralytics import YOLO
import numpy as np

def test_yolo_detection():
    """Test what objects YOLO can detect in your environment"""
    
    print("🔍 YOLO Object Detection Test")
    print("=" * 40)
    
    # Load YOLO model
    model = YOLO('yolov8n.pt')
    
    # Try to access webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Cannot access webcam")
        return
    
    print("📹 Webcam opened successfully")
    print("📋 Detectable items for retail system:")
    print("   - bottle, cup, bowl")
    print("   - banana, apple, orange")
    print("   - scissors, teddy bear")
    print("   - knife, fork, spoon")
    print("\n🎯 Looking for objects...")
    print("Press 'q' to quit, 's' to save current detection")
    
    frame_count = 0
    detected_classes = set()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Run YOLO detection every 5 frames
        if frame_count % 5 == 0:
            results = model(frame, verbose=False)
            
            # Draw detections
            annotated_frame = frame.copy()
            
            for r in results:
                boxes = r.boxes
                if boxes is not None:
                    for box in boxes:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        confidence = round(float(box.conf[0]), 2)
                        class_id = int(box.cls[0])
                        class_name = model.names[class_id]
                        
                        detected_classes.add(class_name)
                        
                        # Draw bounding box
                        color = (0, 255, 0) if class_name != "person" else (255, 0, 0)
                        cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                        cv2.putText(annotated_frame, f'{class_name} {confidence}', 
                                   (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                        
                        # Check if it's a retail item
                        retail_items = ["bottle", "cup", "bowl", "banana", "apple", "orange", "scissors", "teddy bear", "knife", "fork", "spoon"]
                        if class_name in retail_items:
                            print(f"🎯 RETAIL ITEM DETECTED: {class_name} (confidence: {confidence})")
            
            # Show current detections
            cv2.putText(annotated_frame, f"Detected: {', '.join(detected_classes) if detected_classes else 'None'}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            cv2.imshow('YOLO Object Detection Test', annotated_frame)
        
        # Handle key presses
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            cv2.imwrite('detection_test.jpg', annotated_frame)
            print("📷 Screenshot saved as detection_test.jpg")
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n📊 Detection Summary:")
    print(f"   - Total classes detected: {len(detected_classes)}")
    print(f"   - Detected classes: {list(detected_classes)}")
    
    retail_items = ["bottle", "cup", "bowl", "banana", "apple", "orange", "scissors", "teddy bear", "knife", "fork", "spoon"]
    found_retail_items = [item for item in detected_classes if item in retail_items]
    
    if found_retail_items:
        print(f"   ✅ Retail items found: {found_retail_items}")
    else:
        print(f"   ❌ No retail items detected")
        print(f"\n💡 Suggestions:")
        print(f"   - Place a water bottle in front of camera")
        print(f"   - Hold a coffee cup or mug")
        print(f"   - Show a banana or apple")
        print(f"   - Try different lighting/angles")

if __name__ == "__main__":
    test_yolo_detection()