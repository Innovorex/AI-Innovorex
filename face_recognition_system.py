#!/usr/bin/env python3

import cv2
import numpy as np
import face_recognition
import pickle
import os
import json
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
import time

class FaceRecognizer:
    """Face recognition system for retail customer identification"""
    
    def __init__(self, face_database_path: str = "face_database.pkl", 
                 known_faces_dir: str = "known_faces"):
        self.face_database_path = face_database_path
        self.known_faces_dir = known_faces_dir
        
        # Face recognition parameters
        self.face_detection_model = "hog"  # or "cnn" for GPU
        self.face_recognition_tolerance = 0.7  # Increased tolerance for better matching
        self.num_jitters = 2  # More jitters for better encoding
        
        # Create directories if they don't exist
        os.makedirs(known_faces_dir, exist_ok=True)
        
        # Load or initialize face database
        self.face_encodings = []
        self.face_names = []
        self.load_face_database()
        
        # Face recognition state
        self.recent_recognitions = defaultdict(list)
        self.recognition_threshold = 1  # Reduced threshold for faster recognition
        self.recognition_window = 1.0   # Shorter time window
        
        # Initialize OpenCV face cascade as fallback
        try:
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        except:
            print("Warning: OpenCV face cascade not available")
            self.face_cascade = None
        
        print(f"Face Recognition System initialized with {len(self.face_names)} known faces")
    
    def load_face_database(self):
        """Load face encodings and names from database file"""
        if os.path.exists(self.face_database_path):
            try:
                with open(self.face_database_path, 'rb') as f:
                    data = pickle.load(f)
                    self.face_encodings = data.get('encodings', [])
                    self.face_names = data.get('names', [])
                print(f"Loaded {len(self.face_names)} faces from database")
            except Exception as e:
                print(f"Error loading face database: {e}")
                self.face_encodings = []
                self.face_names = []
        else:
            print("No existing face database found. Starting fresh.")
            self.scan_known_faces_directory()
    
    def save_face_database(self):
        """Save face encodings and names to database file"""
        try:
            data = {
                'encodings': self.face_encodings,
                'names': self.face_names
            }
            with open(self.face_database_path, 'wb') as f:
                pickle.dump(data, f)
            print(f"Saved {len(self.face_names)} faces to database")
        except Exception as e:
            print(f"Error saving face database: {e}")
    
    def scan_known_faces_directory(self):
        """Scan known_faces directory and encode all face images"""
        if not os.path.exists(self.known_faces_dir):
            return
        
        for filename in os.listdir(self.known_faces_dir):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                # Use filename (without extension) as person name
                person_name = os.path.splitext(filename)[0]
                image_path = os.path.join(self.known_faces_dir, filename)
                
                if self.add_known_face(image_path, person_name):
                    print(f"Added {person_name} from {filename}")
        
        if self.face_encodings:
            self.save_face_database()
    
    def add_known_face(self, image_path: str, person_name: str) -> bool:
        """Add a new face to the recognition database"""
        try:
            # Load image
            image = face_recognition.load_image_file(image_path)
            
            # Find face encodings
            face_encodings = face_recognition.face_encodings(
                image, 
                num_jitters=self.num_jitters,
                model="small"
            )
            
            if len(face_encodings) == 0:
                print(f"No face found in {image_path}")
                return False
            
            if len(face_encodings) > 1:
                print(f"Multiple faces found in {image_path}, using the first one")
            
            # Add to database
            self.face_encodings.append(face_encodings[0])
            self.face_names.append(person_name)
            
            return True
            
        except Exception as e:
            print(f"Error processing {image_path}: {e}")
            return False
    
    def register_new_face(self, frame: np.ndarray, person_name: str, 
                         face_location: Tuple[int, int, int, int]) -> bool:
        """Register a new face from a video frame"""
        try:
            print(f"Registering face with location: {face_location}")
            
            # Convert frame to RGB first
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Use the face location directly with the full frame instead of cropping
            face_encodings = face_recognition.face_encodings(
                rgb_frame,
                known_face_locations=[face_location],  # Use the detected location
                num_jitters=3,  # More jitters for registration
                model="small"
            )
            
            print(f"Face encodings found: {len(face_encodings)}")
            
            if len(face_encodings) == 0:
                print("No face encoding found with detected location")
                
                # Fallback: try to extract and encode the face region
                top, right, bottom, left = face_location
                
                # Add some padding to ensure we get the full face
                padding = 20
                top = max(0, top - padding)
                left = max(0, left - padding) 
                bottom = min(frame.shape[0], bottom + padding)
                right = min(frame.shape[1], right + padding)
                
                face_image = rgb_frame[top:bottom, left:right]
                
                if face_image.size == 0:
                    print("Face region is empty")
                    return False
                
                # Try encoding the cropped face
                face_encodings = face_recognition.face_encodings(
                    face_image,
                    num_jitters=3,
                    model="small"
                )
                
                print(f"Fallback encoding found: {len(face_encodings)}")
            
            if len(face_encodings) == 0:
                print("No face encoding found in the selected region")
                return False
            
            # Add to database
            self.face_encodings.append(face_encodings[0])
            self.face_names.append(person_name)
            
            # Save image for reference (use the padded face region)
            top, right, bottom, left = face_location
            padding = 20
            top = max(0, top - padding)
            left = max(0, left - padding) 
            bottom = min(frame.shape[0], bottom + padding)
            right = min(frame.shape[1], right + padding)
            
            face_image_bgr = frame[top:bottom, left:right]
            face_image_path = os.path.join(self.known_faces_dir, f"{person_name}.jpg")
            cv2.imwrite(face_image_path, face_image_bgr)
            
            # Save database
            self.save_face_database()
            
            print(f"Successfully registered {person_name}")
            return True
            
        except Exception as e:
            print(f"Error registering face: {e}")
            return False
    
    def _opencv_face_detection(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Fallback face detection using OpenCV Haar cascades"""
        if self.face_cascade is None:
            return []
        
        try:
            # Convert to grayscale for OpenCV detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30)
            )
            
            # Convert from (x, y, w, h) to (top, right, bottom, left) format
            face_locations = []
            for (x, y, w, h) in faces:
                # face_recognition format: (top, right, bottom, left)
                face_locations.append((y, x + w, y + h, x))
            
            print(f"OpenCV detection: Found {len(face_locations)} faces")
            return face_locations
            
        except Exception as e:
            print(f"OpenCV face detection error: {e}")
            return []
    
    def detect_faces_only(self, frame: np.ndarray) -> List[Dict]:
        """Detect faces without recognition (for registration)"""
        # Convert BGR to RGB first
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Try multiple detection methods
        face_locations = []
        
        try:
            face_locations = face_recognition.face_locations(rgb_frame, model="hog")
            if not face_locations:
                face_locations = face_recognition.face_locations(
                    rgb_frame, 
                    model="hog", 
                    number_of_times_to_upsample=1
                )
            if not face_locations:
                face_locations = self._opencv_face_detection(frame)
        except Exception as e:
            print(f"Face detection error: {e}")
            face_locations = self._opencv_face_detection(frame)
        
        print(f"Face detection (registration): Found {len(face_locations)} faces")
        
        # Return all detected faces as "Unknown" for registration
        results = []
        for face_location in face_locations:
            results.append({
                'name': 'Unknown',
                'location': face_location,
                'confidence': 0.0,
                'stable': False,
                'recent_count': 0,
                'avg_confidence': 0.0
            })
        
        return results
    
    def recognize_faces(self, frame: np.ndarray) -> List[Dict]:
        """Recognize faces in a frame and return results"""
        # If no known faces, use detection only
        if len(self.face_encodings) == 0:
            return self.detect_faces_only(frame)
        
        # Convert BGR to RGB first
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Try multiple detection methods for better results
        face_locations = []
        
        # Method 1: Simple HOG detection
        try:
            face_locations = face_recognition.face_locations(rgb_frame, model="hog")
            if not face_locations:
                # Method 2: HOG with upsampling
                face_locations = face_recognition.face_locations(
                    rgb_frame, 
                    model="hog", 
                    number_of_times_to_upsample=1
                )
            if not face_locations:
                # Method 3: OpenCV Haar cascade fallback
                face_locations = self._opencv_face_detection(frame)
        except Exception as e:
            print(f"Face detection error: {e}")
            # Try OpenCV fallback
            face_locations = self._opencv_face_detection(frame)
        
        # Debug output
        print(f"Face detection: Found {len(face_locations)} faces")
        
        if len(face_locations) == 0:
            return []
        
        # Get face encodings
        face_encodings = face_recognition.face_encodings(
            rgb_frame, 
            face_locations,
            num_jitters=1,
            model="small"
        )
        
        results = []
        current_time = time.time()
        
        for face_encoding, face_location in zip(face_encodings, face_locations):
            # Compare with known faces (double-check we have faces to compare)
            if len(self.face_encodings) == 0:
                # No known faces, mark as unknown
                results.append({
                    'name': 'Unknown',
                    'location': face_location,
                    'confidence': 0.0,
                    'stable': False,
                    'recent_count': 0,
                    'avg_confidence': 0.0
                })
                continue
            
            distances = face_recognition.face_distance(self.face_encodings, face_encoding)
            best_match_index = np.argmin(distances)
            
            if distances[best_match_index] <= self.face_recognition_tolerance:
                name = self.face_names[best_match_index]
                confidence = 1.0 - distances[best_match_index]
                
                # Debug information
                print(f"Face recognized: {name} (confidence: {confidence:.3f}, distance: {distances[best_match_index]:.3f})")
                
                # Add to recent recognitions for stability
                self.recent_recognitions[name].append((current_time, confidence))
                
                # Clean old recognitions
                self.recent_recognitions[name] = [
                    (t, c) for t, c in self.recent_recognitions[name] 
                    if current_time - t < self.recognition_window
                ]
                
                # Check if we have enough confident recognitions
                recent_count = len(self.recent_recognitions[name])
                avg_confidence = np.mean([c for t, c in self.recent_recognitions[name]])
                
                stable_recognition = recent_count >= self.recognition_threshold
                
                results.append({
                    'name': name,
                    'location': face_location,
                    'confidence': confidence,
                    'stable': stable_recognition,
                    'recent_count': recent_count,
                    'avg_confidence': avg_confidence
                })
            else:
                # Unknown face
                results.append({
                    'name': 'Unknown',
                    'location': face_location,
                    'confidence': 0.0,
                    'stable': False,
                    'recent_count': 0,
                    'avg_confidence': 0.0
                })
        
        return results
    
    def draw_face_recognition_results(self, frame: np.ndarray, recognition_results: List[Dict]) -> np.ndarray:
        """Draw face recognition results on frame"""
        for result in recognition_results:
            top, right, bottom, left = result['location']
            name = result['name']
            confidence = result['confidence']
            stable = result['stable']
            
            # Choose colors based on recognition status
            if name == 'Unknown':
                color = (0, 0, 255)  # Red for unknown
                label = "Unknown"
            elif stable:
                color = (0, 255, 0)  # Green for stable recognition
                label = f"{name} ({confidence:.2f})"
            else:
                color = (0, 255, 255)  # Yellow for unstable recognition
                label = f"{name}? ({confidence:.2f})"
            
            # Draw rectangle around face
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # Draw label background
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            
            # Draw label text
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(frame, label, (left + 6, bottom - 6), font, 0.6, (255, 255, 255), 1)
        
        return frame
    
    def get_stable_recognitions(self, recognition_results: List[Dict]) -> List[Dict]:
        """Filter recognition results to only return stable recognitions"""
        return [result for result in recognition_results if result['stable'] and result['name'] != 'Unknown']
    
    def reset_recognition_history(self):
        """Reset recent recognition history"""
        self.recent_recognitions.clear()
    
    def get_known_faces_count(self) -> int:
        """Get number of known faces in database"""
        return len(self.face_names)
    
    def get_known_faces_list(self) -> List[str]:
        """Get list of known face names"""
        return self.face_names.copy()
    
    def remove_known_face(self, person_name: str) -> bool:
        """Remove a known face from the database"""
        if person_name in self.face_names:
            index = self.face_names.index(person_name)
            self.face_names.pop(index)
            self.face_encodings.pop(index)
            self.save_face_database()
            
            # Remove image file if exists
            image_path = os.path.join(self.known_faces_dir, f"{person_name}.jpg")
            if os.path.exists(image_path):
                os.remove(image_path)
            
            print(f"Removed {person_name} from database")
            return True
        return False

class PersonTracker:
    """Enhanced person tracker that combines YOLO tracking with face recognition"""
    
    def __init__(self, face_recognizer: FaceRecognizer):
        self.face_recognizer = face_recognizer
        
        # Tracking state
        self.person_identities = {}  # track_id -> person_name mapping
        self.identity_history = defaultdict(list)  # track_id -> [(timestamp, name, confidence)]
        self.identity_window = 3.0  # Time window for identity votes
        
    def update_person_identities(self, current_persons: Dict, recognition_results: List[Dict]) -> Dict[int, str]:
        """Update person identities based on face recognition results"""
        current_time = time.time()
        
        # Get stable recognitions
        stable_recognitions = self.face_recognizer.get_stable_recognitions(recognition_results)
        
        # Match stable recognitions to tracked persons
        for recognition in stable_recognitions:
            face_top, face_right, face_bottom, face_left = recognition['location']
            face_center = ((face_left + face_right) // 2, (face_top + face_bottom) // 2)
            
            # Find closest person
            best_person_id = None
            min_distance = float('inf')
            
            for person_id, person_info in current_persons.items():
                p_x1, p_y1, p_x2, p_y2 = person_info['bbox']
                person_center = ((p_x1 + p_x2) // 2, (p_y1 + p_y2) // 2)
                
                # Calculate distance between face and person centers
                distance = np.sqrt((face_center[0] - person_center[0])**2 + 
                                 (face_center[1] - person_center[1])**2)
                
                if distance < min_distance and distance < 100:  # 100 pixel threshold
                    min_distance = distance
                    best_person_id = person_id
            
            # Update identity for the matched person
            if best_person_id is not None:
                self.identity_history[best_person_id].append((
                    current_time, 
                    recognition['name'], 
                    recognition['confidence']
                ))
        
        # Clean old identity history and determine stable identities
        for person_id in list(self.identity_history.keys()):
            # Remove old entries
            self.identity_history[person_id] = [
                (t, name, conf) for t, name, conf in self.identity_history[person_id]
                if current_time - t < self.identity_window
            ]
            
            # Determine most likely identity
            if self.identity_history[person_id]:
                # Count votes for each name
                name_votes = defaultdict(list)
                for t, name, conf in self.identity_history[person_id]:
                    name_votes[name].append(conf)
                
                # Choose name with highest average confidence
                best_name = max(name_votes.items(), key=lambda x: np.mean(x[1]))[0]
                avg_confidence = np.mean(name_votes[best_name])
                vote_count = len(name_votes[best_name])
                
                # Only assign identity if we have enough votes with good confidence
                if vote_count >= 1 and avg_confidence >= 0.3:  # Lowered requirements
                    self.person_identities[person_id] = best_name
                elif person_id in self.person_identities:
                    # Remove unstable identity
                    del self.person_identities[person_id]
            elif person_id in self.person_identities:
                # Remove identity if no recent recognitions
                del self.person_identities[person_id]
        
        # Clean up identities for persons that are no longer tracked
        active_person_ids = set(current_persons.keys())
        for person_id in list(self.person_identities.keys()):
            if person_id not in active_person_ids:
                del self.person_identities[person_id]
                if person_id in self.identity_history:
                    del self.identity_history[person_id]
        
        return self.person_identities.copy()
    
    def get_person_name(self, person_id: int) -> str:
        """Get the name of a person by their track ID"""
        return self.person_identities.get(person_id, f"Person_{person_id}")
    
    def reset_identities(self):
        """Reset all person identities"""
        self.person_identities.clear()
        self.identity_history.clear()
    
    def debug_face_database(self):
        """Debug function to check face database status"""
        print(f"\n=== Face Database Debug ===")
        print(f"Database file: {self.face_recognizer.face_database_path}")
        print(f"Known faces directory: {self.face_recognizer.known_faces_dir}")
        print(f"Number of faces in database: {len(self.face_recognizer.face_names)}")
        print(f"Face names: {self.face_recognizer.face_names}")
        print(f"Recognition tolerance: {self.face_recognizer.face_recognition_tolerance}")
        print(f"Database file exists: {os.path.exists(self.face_recognizer.face_database_path)}")
        
        if os.path.exists(self.face_recognizer.known_faces_dir):
            face_files = [f for f in os.listdir(self.face_recognizer.known_faces_dir) 
                         if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            print(f"Face image files: {face_files}")
        print("=========================\n")