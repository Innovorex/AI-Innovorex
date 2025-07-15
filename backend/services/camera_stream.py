# services/camera_stream.py

import cv2
import threading
import time

class CameraStream:
    def __init__(self, src=0):
        self.src = src
        self.cap = cv2.VideoCapture(self.src)
        self.stopped = False
        self.frame = None

        if not self.cap.isOpened():
            raise RuntimeError(f"❌ Failed to open camera source: {self.src}")

    def start(self):
        from threading import Thread
        Thread(target=self.update, args=(), daemon=True).start()
        return self

    def update(self):
        retry_count = 0
        max_retries = 10
        while not self.stopped:
            try:
                if not self.cap.isOpened():
                    print("⚠️ Stream not open")
                    time.sleep(1)
                    continue
                grabbed, frame = self.cap.read()
                if not grabbed or frame is None:
                    print("⚠️ No frame, retrying...")
                    retry_count += 1
                    if retry_count >= max_retries:
                        print("❌ Max retries reached, stopping thread.")
                        break
                    time.sleep(1)
                    continue

                self.frame = frame
                retry_count = 0  # reset on success

            except cv2.error as e:
                print("❌ OpenCV error during read:", str(e))
                time.sleep(1)
                continue



    def read(self):
        return self.frame

    def stop(self):
        self.stopped = True
        if self.cap:
            self.cap.release()
