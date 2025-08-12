/**
 * MediaPipe Face Detection for Flutter Web
 * Provides real-time face detection capabilities
 */

class MediaPipeFaceDetector {
    constructor() {
        this.faceDetection = null;
        this.camera = null;
        this.videoElement = null;
        this.canvasElement = null;
        this.isInitialized = false;
        this.isRunning = false;
        this.onFaceDetectedCallback = null;
        this.faceDetectedCount = 0;
        this.lastDetectionTime = 0;
        this.detectionCooldown = 2000; // 2 seconds between captures
    }

    async initialize() {
        try {
            console.log('Initializing MediaPipe Face Detection...');
            
            // Get video and canvas elements
            this.videoElement = document.getElementById('mediapipe-video');
            this.canvasElement = document.getElementById('mediapipe-canvas');
            
            if (!this.videoElement || !this.canvasElement) {
                throw new Error('Required HTML elements not found');
            }

            // Initialize MediaPipe Face Detection
            this.faceDetection = new FaceDetection({
                locateFile: (file) => {
                    return `https://cdn.jsdelivr.net/npm/@mediapipe/face_detection/${file}`;
                }
            });

            // Configure face detection
            this.faceDetection.setOptions({
                model: 'short',  // Use short-range model for better performance
                minDetectionConfidence: 0.5
            });

            // Set up results callback
            this.faceDetection.onResults((results) => {
                this.onResults(results);
            });

            // Initialize camera
            this.camera = new Camera(this.videoElement, {
                onFrame: async () => {
                    if (this.isRunning) {
                        await this.faceDetection.send({ image: this.videoElement });
                    }
                },
                width: 1280,
                height: 720
            });

            this.isInitialized = true;
            console.log('MediaPipe Face Detection initialized successfully');
            return true;

        } catch (error) {
            console.error('Failed to initialize MediaPipe Face Detection:', error);
            return false;
        }
    }

    async startDetection() {
        if (!this.isInitialized) {
            const initialized = await this.initialize();
            if (!initialized) {
                return false;
            }
        }

        try {
            console.log('Starting face detection...');
            this.isRunning = true;
            await this.camera.start();
            console.log('Face detection started successfully');
            return true;
        } catch (error) {
            console.error('Failed to start face detection:', error);
            this.isRunning = false;
            return false;
        }
    }

    async stopDetection() {
        try {
            console.log('Stopping face detection...');
            this.isRunning = false;
            if (this.camera) {
                this.camera.stop();
            }
            console.log('Face detection stopped');
            return true;
        } catch (error) {
            console.error('Failed to stop face detection:', error);
            return false;
        }
    }

    onResults(results) {
        if (!this.isRunning) return;

        const currentTime = Date.now();
        
        // Check if faces are detected
        if (results.detections && results.detections.length > 0) {
            this.faceDetectedCount++;
            
            // Only trigger callback if cooldown period has passed
            if (currentTime - this.lastDetectionTime > this.detectionCooldown) {
                console.log(`Face detected! Count: ${this.faceDetectedCount}, Confidence: ${results.detections[0].score}`);
                
                // Capture image and send to Flutter
                this.captureAndSendImage();
                this.lastDetectionTime = currentTime;
            }
        }
    }

    captureAndSendImage() {
        try {
            // Set canvas size to match video
            const video = this.videoElement;
            const canvas = this.canvasElement;
            
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            
            // Draw video frame to canvas
            const ctx = canvas.getContext('2d');
            ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
            
            // Convert to blob and send to Flutter
            canvas.toBlob((blob) => {
                if (blob) {
                    console.log('Image captured, size:', blob.size);
                    
                    // Convert blob to base64 for Flutter
                    const reader = new FileReader();
                    reader.onload = () => {
                        const base64Data = reader.result.split(',')[1];
                        this.sendImageToFlutter(base64Data);
                    };
                    reader.readAsDataURL(blob);
                }
            }, 'image/jpeg', 0.8);
            
        } catch (error) {
            console.error('Failed to capture image:', error);
        }
    }

    sendImageToFlutter(base64Data) {
        try {
            // Send to Flutter via postMessage
            if (window.flutter_inappwebview) {
                // For Flutter WebView
                window.flutter_inappwebview.callHandler('onFaceDetected', base64Data);
            } else if (window.parent) {
                // For Flutter Web
                window.parent.postMessage({
                    type: 'face_detected',
                    data: base64Data
                }, '*');
            }
            
            // Also try direct callback if available
            if (this.onFaceDetectedCallback) {
                this.onFaceDetectedCallback(base64Data);
            }
            
            console.log('Image sent to Flutter');
            
        } catch (error) {
            console.error('Failed to send image to Flutter:', error);
        }
    }

    setFaceDetectedCallback(callback) {
        this.onFaceDetectedCallback = callback;
    }

    getStats() {
        return {
            isInitialized: this.isInitialized,
            isRunning: this.isRunning,
            faceDetectedCount: this.faceDetectedCount
        };
    }
}

// Global instance
window.mediaPipeFaceDetector = new MediaPipeFaceDetector();

// Expose functions to Flutter
window.startFaceDetection = async () => {
    return await window.mediaPipeFaceDetector.startDetection();
};

window.stopFaceDetection = async () => {
    return await window.mediaPipeFaceDetector.stopDetection();
};

window.getFaceDetectionStats = () => {
    return window.mediaPipeFaceDetector.getStats();
};

window.setFaceDetectedCallback = (callback) => {
    window.mediaPipeFaceDetector.setFaceDetectedCallback(callback);
};

// Listen for messages from Flutter
window.addEventListener('message', (event) => {
    if (event.data && event.data.type) {
        switch (event.data.type) {
            case 'start_face_detection':
                window.startFaceDetection();
                break;
            case 'stop_face_detection':
                window.stopFaceDetection();
                break;
            case 'get_stats':
                const stats = window.getFaceDetectionStats();
                event.source.postMessage({
                    type: 'face_detection_stats',
                    data: stats
                }, '*');
                break;
        }
    }
});

console.log('MediaPipe Face Detection bridge loaded');