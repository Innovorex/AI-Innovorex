import cv2
import numpy as np
import insightface
from insightface.app import FaceAnalysis
import base64
import io
from PIL import Image
import json
from typing import List, Tuple, Optional
import os

class FaceService:
    def __init__(self):
        self.app = FaceAnalysis(providers=['CPUExecutionProvider'])
        self.app.prepare(ctx_id=0, det_size=(640, 640))
    
    def capture_frames_from_stream(self, stream_url: str, num_frames: int = 5) -> List[np.ndarray]:
        cap = cv2.VideoCapture(stream_url)
        frames = []
        
        if not cap.isOpened():
            raise Exception(f"Cannot open camera stream: {stream_url}")
        
        frame_count = 0
        capture_interval = 30
        
        while len(frames) < num_frames:
            ret, frame = cap.read()
            if not ret:
                break
                
            if frame_count % capture_interval == 0:
                frames.append(frame.copy())
            
            frame_count += 1
            
            if frame_count > num_frames * capture_interval * 2:
                break
        
        cap.release()
        
        if len(frames) < num_frames:
            print(f"Could only capture {len(frames)} frames, needed {num_frames}")
            raise Exception(f"Could only capture {len(frames)} frames, needed {num_frames}")
        
        print(f"Captured {len(frames)} frames successfully.")
        return frames
    
    def detect_and_extract_embeddings(self, frames: List[np.ndarray], user_name: str) -> Tuple[List[str], List[List[float]]]:
        image_paths = []
        embeddings = []
        
        # Create a directory to save the images
        save_dir = os.path.join("captured_images", user_name)
        try:
            os.makedirs(save_dir, exist_ok=True)
        except Exception as e:
            print(f"Warning: Could not create directory {save_dir}: {e}")
            # Continue without saving files, just process embeddings
        
        for i, frame in enumerate(frames):
            faces = self.app.get(frame)
            
            if len(faces) == 0:
                continue
            
            if len(faces) > 1:
                raise Exception("Multiple faces detected in frame")
            
            face = faces[0]
            embedding = face.embedding.tolist()
            
            # Try to save the frame as an image file
            try:
                image_path = os.path.join(save_dir, f"image_{i}.jpg")
                success = cv2.imwrite(image_path, frame)
                if success:
                    image_paths.append(image_path)
                else:
                    # If file save fails, use a placeholder path
                    image_paths.append(f"embedded_image_{user_name}_{i}.jpg")
            except Exception as e:
                print(f"Warning: Could not save image {i}: {e}")
                # Use placeholder path if file saving fails
                image_paths.append(f"embedded_image_{user_name}_{i}.jpg")
            
            embeddings.append(embedding)
            
        if not image_paths:
            raise Exception("No face detected in any of the frames")
        
        return image_paths, embeddings
    
    def compare_embeddings(self, embedding1: List[float], embedding2: List[float], threshold: float = 0.4) -> bool:
        emb1 = np.array(embedding1)
        emb2 = np.array(embedding2)
        
        similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
        
        return similarity > threshold
    
    def process_video_for_recognition(self, video_path: str, target_embeddings: List[List[float]], start_time_str: Optional[str] = None, end_time_str: Optional[str] = None) -> List[dict]:
        cap = cv2.VideoCapture(video_path)
        matches = []
        
        if not cap.isOpened():
            print(f"ERROR: Cannot open video file or stream: {video_path}")
            raise Exception(f"Cannot open video file or stream: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps == 0:
            fps = 30 # Default to 30 FPS for live streams if not available

        # Parse start time
        start_seconds_of_day = 0
        if start_time_str:
            try:
                parts = list(map(int, start_time_str.split(':')))
                h = parts[0]
                m = parts[1]
                s = parts[2] if len(parts) > 2 else 0
                start_seconds_of_day = h * 3600 + m * 60 + s
            except ValueError:
                print(f"Warning: Invalid start_time_str format: {start_time_str}. Assuming 00:00:00.")
                start_seconds_of_day = 0

        # Parse end time if provided for playback
        end_seconds_of_day = float('inf')
        if end_time_str:
            try:
                parts = list(map(int, end_time_str.split(':')))
                h = parts[0]
                m = parts[1]
                s = parts[2] if len(parts) > 2 else 0
                end_seconds_of_day = h * 3600 + m * 60 + s
            except ValueError:
                print(f"Warning: Invalid end_time_str format: {end_time_str}. Processing until stream ends.")
                # If end_time_str is invalid, treat it as no end time specified.

        frame_count = 0
        consecutive_frame_read_failures = 0
        max_consecutive_failures = int(fps * 15) # 15 seconds of no frames
        
        while True:
            ret, frame = cap.read()
            if not ret:
                consecutive_frame_read_failures += 1
                if consecutive_frame_read_failures >= max_consecutive_failures:
                    current_pos = cap.get(cv2.CAP_PROP_POS_FRAMES)
                    print(f"WARNING: Stream read timeout or end of file reached. No frames received for {max_consecutive_failures/fps} seconds. Current frame position: {current_pos}")
                    if "rtsp" in video_path: # For live streams, we might not have a total frame count
                        break
                    else:
                        raise Exception(f"Stream read timeout: No frames received for {max_consecutive_failures/fps} seconds.")
                
                print(f"WARNING: Failed to read frame at position {cap.get(cv2.CAP_PROP_POS_FRAMES)}. Consecutive failures: {consecutive_frame_read_failures}")
                continue
            else:
                consecutive_frame_read_failures = 0

            timestamp_in_video = frame_count / fps
            actual_timestamp_seconds = start_seconds_of_day + timestamp_in_video

            # Stop if current time exceeds end time for playback
            if actual_timestamp_seconds > end_seconds_of_day:
                print(f"Reached end of requested playback segment at {actual_timestamp_seconds}s.")
                break

            # Process one frame per minute based on absolute time
            # This ensures processing happens at 00s, 01s, 02s etc. of each minute
            # relative to the start_time_str.
            if int(actual_timestamp_seconds) % 60 == 0 and (frame_count == 0 or int(actual_timestamp_seconds) != int((frame_count - 1) / fps + start_seconds_of_day)):
                print(f"Processing frame {frame_count} at absolute timestamp {actual_timestamp_seconds:.2f}s")
                faces = self.app.get(frame)
                
                for face in faces:
                    face_embedding = face.embedding.tolist()
                    for target_embedding in target_embeddings:
                        similarity = self.compare_embeddings(face_embedding, target_embedding)
                        if similarity > self.compare_embeddings.__defaults__[0]:
                            h = int(actual_timestamp_seconds // 3600) % 24
                            m = int((actual_timestamp_seconds % 3600) // 60)
                            s = int(actual_timestamp_seconds % 60)
                            time_str = f"{h:02d}:{m:02d}:{s:02d}"
                            matches.append({
                                'timestamp': time_str,
                                'frame_number': frame_count,
                                'confidence': self._calculate_confidence(face_embedding, target_embedding)
                            })
                            break
            
            frame_count += 1
        
        cap.release()
        return matches
    
    def _calculate_confidence(self, embedding1: List[float], embedding2: List[float]) -> float:
        emb1 = np.array(embedding1)
        emb2 = np.array(embedding2)
        similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
        return float(similarity)
