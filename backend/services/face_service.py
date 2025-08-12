import cv2
import numpy as np
import insightface
from insightface.app import FaceAnalysis
from typing import List, Tuple, Optional, Dict, Any
import os
import json
from datetime import datetime

class FaceService:
    def __init__(self):
        self.app = FaceAnalysis(providers=['CPUExecutionProvider'])
        self.app.prepare(ctx_id=0, det_size=(640, 640))
        self.unknown_threshold = 0.4  # Threshold for known vs unknown faces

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
        save_dir = os.path.join("captured_images", user_name)
        try:
            os.makedirs(save_dir, exist_ok=True)
        except Exception as e:
            print(f"Warning: Could not create directory {save_dir}: {e}")
        for i, frame in enumerate(frames):
            faces = self.app.get(frame)
            if len(faces) == 0:
                continue
            if len(faces) > 1:
                raise Exception("Multiple faces detected in frame")
            face = faces[0]
            embedding = face.embedding.tolist()
            try:
                image_path = os.path.join(save_dir, f"image_{i}.jpg")
                success = cv2.imwrite(image_path, frame)
                if success:
                    image_paths.append(image_path)
                else:
                    image_paths.append(f"embedded_image_{user_name}_{i}.jpg")
            except Exception as e:
                print(f"Warning: Could not save image {i}: {e}")
                image_paths.append(f"embedded_image_{user_name}_{i}.jpg")
            embeddings.append(embedding)
        if not image_paths:
            raise Exception("No face detected in any of the frames")
        return image_paths, embeddings

    def compare_embeddings(self, embedding1: List[float], embedding2: List[float], threshold: float = 0.4) -> bool:
        emb1 = np.array(embedding1)
        emb2 = np.array(embedding2)
        # Cosine similarity calculation
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        if norm1 == 0 or norm2 == 0:
            return False # Avoid division by zero if embeddings are zero vectors
        similarity = np.dot(emb1, emb2) / (norm1 * norm2)
        return similarity > threshold

    # Modified to accept all_user_data and perform recognition in a single pass
    def process_video_for_recognition(self, video_path: str, all_user_data: List[Dict[str, Any]], start_time_str: Optional[str] = None, end_time_str: Optional[str] = None) -> List[dict]:
        # Handle different video sources
        if isinstance(video_path, int) or video_path.isdigit():
            # Direct camera index (0, 1, 2, etc.)
            cap = cv2.VideoCapture(int(video_path))
        elif video_path.startswith("rtsp://"):
            # RTSP stream
            cap = cv2.VideoCapture(video_path)
        else:
            # File path or other video source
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
                    break
                print(f"WARNING: Failed to read frame at position {cap.get(cv2.CAP_PROP_POS_FRAMES)}. Consecutive failures: {consecutive_frame_read_failures}")
                frame_count += 1
                continue
            else:
                consecutive_frame_read_failures = 0

            timestamp_in_video = frame_count / fps
            actual_timestamp_seconds = start_seconds_of_day + timestamp_in_video

            # Stop if current time exceeds end time for playback
            if actual_timestamp_seconds > end_seconds_of_day:
                print(f"Reached end of requested playback segment at {actual_timestamp_seconds:.2f}s.")
                break

            # Process one frame every 60 seconds based on absolute time
            # This condition ensures we process frames at the start of each minute
            if int(actual_timestamp_seconds) % 60 == 0 and (
                frame_count == 0 or int(actual_timestamp_seconds) != int((frame_count - 1) / fps + start_seconds_of_day)
            ):
                print(f"Processing frame {frame_count} at absolute timestamp {actual_timestamp_seconds:.2f}s")
                
                # Detect faces ONCE per frame
                faces = self.app.get(frame)
                
                # Iterate through each detected face in the frame
                for face in faces:
                    face_embedding = face.embedding.tolist()
                    
                    # Iterate through all registered users to find a match for this detected face
                    for user_data in all_user_data:
                        user_id = user_data["id"]
                        user_name = user_data["name"]
                        user_embeddings_list = user_data["embeddings"] # This is a list of embeddings for the current user

                        # Compare the detected face embedding against all embeddings of the current user
                        for target_embedding in user_embeddings_list:
                            similarity = self.compare_embeddings(face_embedding, target_embedding)
                            if similarity: # compare_embeddings returns True if similarity > threshold
                                h = int(actual_timestamp_seconds // 3600) % 24
                                m = int((actual_timestamp_seconds % 3600) // 60)
                                s = int(actual_timestamp_seconds % 60)
                                time_str = f"{h:02d}:{m:02d}:{s:02d}"
                                matches.append({
                                    'user_id': user_id,
                                    'name': user_name,
                                    'timestamp': time_str,
                                    'frame_number': frame_count,
                                    'confidence': self._calculate_confidence(face_embedding, target_embedding)
                                })
                                # Once a match is found for this face with any of the user's embeddings,
                                # break from the inner loop (target_embedding) to avoid duplicate matches for the same user.
                                break 
                        
                        # If a match was found for this face with any embedding of the current user,
                        # break from the user_data loop to avoid redundant checks for this face.
                        # This assumes we only need to identify the user once per detected face.
                        if any(self.compare_embeddings(face_embedding, te) for te in user_embeddings_list):
                            break # Break from user_data loop if a match was found for this face

            frame_count += 1

        cap.release()
        return matches

    def _calculate_confidence(self, embedding1: List[float], embedding2: List[float]) -> float:
        emb1 = np.array(embedding1)
        emb2 = np.array(embedding2)
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        if norm1 == 0 or norm2 == 0:
            return 0.0 # Avoid division by zero
        similarity = np.dot(emb1, emb2) / (norm1 * norm2)
        return float(similarity)

    def recognize_face_from_bytes(self, image_bytes: bytes, all_users_data: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        Recognizes a face from image bytes for attendance logging.
        Returns user info if recognized, None otherwise.
        """
        if not image_bytes:
            return None

        try:
            import io
            from PIL import Image
            
            # Convert bytes to numpy array
            img_pil = Image.open(io.BytesIO(image_bytes)).convert('RGB')
            img_np = np.array(img_pil)
            
            # Detect faces
            faces = self.app.get(img_np)
            if not faces:
                print("No faces detected in the image")
                return None
                
            # Take the first detected face
            target_face_embedding = faces[0].embedding.tolist()
            print(f"Face detected, embedding shape: {len(target_face_embedding)}")
            
            # Compare with all registered users
            best_match = None
            highest_similarity = -1
            RECOGNITION_THRESHOLD = 0.2  # Lowered threshold for better matching
            
            print(f"Checking {len(all_users_data)} registered users")
            for user_data in all_users_data:
                user_embeddings = user_data.get("embeddings", [])
                print(f"User {user_data['name']}: {len(user_embeddings)} embeddings")
                
                for stored_embedding in user_embeddings:
                    confidence = self._calculate_confidence(target_face_embedding, stored_embedding)
                    print(f"  Confidence with {user_data['name']}: {confidence:.4f}")
                    if confidence > highest_similarity and confidence > RECOGNITION_THRESHOLD:
                        highest_similarity = confidence
                        best_match = {
                            "user_id": user_data["id"],
                            "name": user_data["name"],
                            "confidence": confidence
                        }
                        print(f"  New best match: {user_data['name']} ({confidence:.4f})")
            
            print(f"Final result: {best_match}")
            return best_match
            
        except Exception as e:
            print(f"Error in face recognition: {e}")
            return None

    def detect_unknown_faces(self, face_embedding: List[float], all_user_data: List[Dict[str, Any]]) -> Tuple[bool, float]:
        """
        Check if a face embedding belongs to an unknown person.
        Returns (is_unknown, max_confidence_against_known)
        """
        max_confidence = -1
        
        for user_data in all_user_data:
            user_embeddings = user_data.get("embeddings", [])
            for stored_embedding in user_embeddings:
                confidence = self._calculate_confidence(face_embedding, stored_embedding)
                max_confidence = max(max_confidence, confidence)
                
                # If confidence is above threshold, this is a known face
                if confidence > self.unknown_threshold:
                    return False, max_confidence
        
        # If no match above threshold found, this is an unknown face
        return True, max_confidence

    def save_unknown_face_image(self, frame: np.ndarray, camera_id: str, frame_number: int) -> str:
        """
        Save unknown face image to filesystem and return the path.
        """
        unknown_faces_dir = os.path.join("unknown_faces", camera_id)
        try:
            os.makedirs(unknown_faces_dir, exist_ok=True)
        except Exception as e:
            print(f"Warning: Could not create directory {unknown_faces_dir}: {e}")
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_filename = f"unknown_{timestamp}_frame_{frame_number}.jpg"
        image_path = os.path.join(unknown_faces_dir, image_filename)
        
        try:
            success = cv2.imwrite(image_path, frame)
            if success:
                return image_path
            else:
                print(f"Failed to save unknown face image: {image_path}")
                return None
        except Exception as e:
            print(f"Error saving unknown face image: {e}")
            return None

    def recognize_face_for_attendance_with_unknown_detection(self, image_bytes: bytes, all_users_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Recognizes a face from image bytes for attendance, also detecting unknown faces.
        Returns either recognized user info or unknown face info.
        """
        if not image_bytes:
            return {"status": "error", "message": "No image data provided"}

        try:
            import io
            from PIL import Image
            
            # Convert bytes to numpy array
            img_pil = Image.open(io.BytesIO(image_bytes)).convert('RGB')
            img_np = np.array(img_pil)
            
            # Detect faces
            faces = self.app.get(img_np)
            if not faces:
                return {"status": "error", "message": "No faces detected in the image"}
                
            # Take the first detected face
            target_face_embedding = faces[0].embedding.tolist()
            
            # First check if it's a known face
            best_match = None
            highest_similarity = -1
            
            for user_data in all_users_data:
                user_embeddings = user_data.get("embeddings", [])
                
                for stored_embedding in user_embeddings:
                    confidence = self._calculate_confidence(target_face_embedding, stored_embedding)
                    if confidence > highest_similarity and confidence > self.unknown_threshold:
                        highest_similarity = confidence
                        best_match = {
                            "user_id": user_data["id"],
                            "name": user_data["name"],
                            "confidence": confidence
                        }
            
            if best_match:
                return {
                    "status": "recognized", 
                    "user": best_match,
                    "face_embedding": target_face_embedding,
                    "image_array": img_np
                }
            else:
                # This is an unknown face
                return {
                    "status": "unknown",
                    "face_embedding": target_face_embedding,
                    "image_array": img_np,
                    "max_confidence_against_known": highest_similarity if highest_similarity > -1 else 0.0
                }
            
        except Exception as e:
            print(f"Error in face recognition with unknown detection: {e}")
            return {"status": "error", "message": f"Error processing image: {str(e)}"}
