#!/usr/bin/env python3
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse
import cv2
import numpy as np
from ultralytics import YOLO
import uvicorn

# Create test app
test_app = FastAPI()

# Load YOLO model
model = YOLO('yolov8n.pt')

@test_app.get("/", response_class=HTMLResponse)
async def test_page():
    return """
<!DOCTYPE html>
<html>
<head>
    <title>YOLO Object Detection Test</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #f0f0f0; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }
        .header { background: #2c3e50; color: white; padding: 15px; border-radius: 8px; margin-bottom: 20px; text-align: center; }
        button { background: #3498db; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; margin: 5px; }
        button:hover { background: #2980b9; }
        .video-container { background: black; width: 100%; height: 400px; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; margin: 10px 0; }
        .results { background: #ecf0f1; padding: 15px; border-radius: 8px; margin: 10px 0; }
        .detected-item { background: #d5edf7; padding: 8px; margin: 5px 0; border-radius: 4px; border-left: 4px solid #3498db; }
        .retail-item { background: #d4edda; border-left-color: #28a745; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 YOLO Object Detection Test</h1>
            <p>Test what objects can be detected for the retail system</p>
        </div>
        
        <div>
            <h3>Instructions:</h3>
            <p>1. Click "Start Test" to activate your webcam</p>
            <p>2. Hold up items in front of your camera:</p>
            <ul>
                <li><strong>Bottles</strong> - water bottle, soda bottle</li>
                <li><strong>Cups</strong> - coffee mug, drinking glass</li>
                <li><strong>Food</strong> - banana, apple, orange</li>
                <li><strong>Objects</strong> - scissors, spoon, fork</li>
            </ul>
            <p>3. Watch for detected items below</p>
        </div>
        
        <button onclick="startTest()" id="testBtn">Start Test</button>
        
        <div class="video-container">
            <video id="webcamVideo" style="max-width: 100%; max-height: 100%; display: none;" autoplay></video>
            <canvas id="webcamCanvas" style="display: none;"></canvas>
            <div id="placeholder">Click "Start Test" to begin</div>
        </div>
        
        <div class="results">
            <h3>Detection Results:</h3>
            <div id="detectionResults">No detections yet...</div>
        </div>
        
        <div class="results">
            <h3>Retail Items Found:</h3>
            <div id="retailItems">None detected yet...</div>
        </div>
    </div>

    <script>
        let webcamStream = null;
        let webcamActive = false;
        let detectedItems = new Set();
        let retailItems = new Set();
        const retailItemsList = ["bottle", "cup", "bowl", "banana", "apple", "orange", "scissors", "teddy bear", "knife", "fork", "spoon"];
        
        function startTest() {
            navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } })
            .then(stream => {
                webcamStream = stream;
                const video = document.getElementById('webcamVideo');
                const canvas = document.getElementById('webcamCanvas');
                const ctx = canvas.getContext('2d');
                const placeholder = document.getElementById('placeholder');
                
                video.srcObject = stream;
                video.style.display = 'block';
                placeholder.style.display = 'none';
                
                canvas.width = 640;
                canvas.height = 480;
                
                webcamActive = true;
                document.getElementById('testBtn').textContent = 'Stop Test';
                document.getElementById('testBtn').onclick = stopTest;
                
                // Send frames for detection
                const sendFrame = () => {
                    if (!webcamActive) return;
                    
                    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
                    canvas.toBlob(blob => {
                        if (!webcamActive) return;
                        
                        const formData = new FormData();
                        formData.append('frame', blob);
                        
                        fetch('/test_detection', {
                            method: 'POST',
                            body: formData
                        })
                        .then(response => response.json())
                        .then(data => {
                            if (data.detections) {
                                updateResults(data.detections);
                            }
                        })
                        .catch(console.error);
                    }, 'image/jpeg', 0.8);
                    
                    setTimeout(sendFrame, 500); // 2 FPS for testing
                };
                
                video.onloadedmetadata = () => {
                    sendFrame();
                };
            })
            .catch(err => {
                alert('Camera access denied: ' + err.message);
            });
        }
        
        function stopTest() {
            webcamActive = false;
            if (webcamStream) {
                webcamStream.getTracks().forEach(track => track.stop());
            }
            document.getElementById('webcamVideo').style.display = 'none';
            document.getElementById('placeholder').style.display = 'block';
            document.getElementById('placeholder').textContent = 'Test stopped';
            document.getElementById('testBtn').textContent = 'Start Test';
            document.getElementById('testBtn').onclick = startTest;
        }
        
        function updateResults(detections) {
            const resultsDiv = document.getElementById('detectionResults');
            const retailDiv = document.getElementById('retailItems');
            
            detections.forEach(detection => {
                detectedItems.add(detection.class_name);
                if (retailItemsList.includes(detection.class_name)) {
                    retailItems.add(detection.class_name);
                }
            });
            
            // Update all detections
            resultsDiv.innerHTML = '';
            if (detectedItems.size === 0) {
                resultsDiv.innerHTML = 'No objects detected yet...';
            } else {
                Array.from(detectedItems).forEach(item => {
                    const div = document.createElement('div');
                    div.className = 'detected-item' + (retailItemsList.includes(item) ? ' retail-item' : '');
                    div.textContent = item;
                    resultsDiv.appendChild(div);
                });
            }
            
            // Update retail items
            retailDiv.innerHTML = '';
            if (retailItems.size === 0) {
                retailDiv.innerHTML = 'No retail items detected yet...';
            } else {
                retailDiv.innerHTML = '<strong>✅ Found retail items:</strong><br>';
                Array.from(retailItems).forEach(item => {
                    const div = document.createElement('div');
                    div.className = 'detected-item retail-item';
                    div.textContent = '🛒 ' + item;
                    retailDiv.appendChild(div);
                });
            }
        }
    </script>
</body>
</html>
    """

@test_app.post("/test_detection")
async def test_detection(frame: UploadFile = File(...)):
    """Test object detection on uploaded frame"""
    try:
        # Read uploaded frame
        contents = await frame.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is not None:
            # Run YOLO detection
            results = model(img, verbose=False)
            
            detections = []
            for r in results:
                boxes = r.boxes
                if boxes is not None:
                    for box in boxes:
                        confidence = round(float(box.conf[0]), 2)
                        class_id = int(box.cls[0])
                        class_name = model.names[class_id]
                        
                        if confidence > 0.5:  # Only high confidence detections
                            detections.append({
                                "class_name": class_name,
                                "confidence": confidence
                            })
            
            return {"status": "success", "detections": detections}
        
        return {"status": "error", "message": "Could not decode image"}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    print("🔍 Starting YOLO Detection Test Server")
    print("🌐 Open your browser to: http://localhost:8004")
    print("📱 Use your laptop webcam to test object detection")
    uvicorn.run(test_app, host="0.0.0.0", port=8004)