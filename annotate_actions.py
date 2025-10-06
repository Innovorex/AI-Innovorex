#!/usr/bin/env python3

import json
import os
import cv2
from typing import Dict, List, Tuple
import argparse

class ActionAnnotator:
    def __init__(self, frames_dir: str, annotations_file: str):
        self.frames_dir = frames_dir
        self.annotations_file = annotations_file
        self.annotations = self.load_annotations()
        self.frame_files = sorted([f for f in os.listdir(frames_dir) if f.endswith('.jpg')])
        self.current_frame_idx = 0
        
    def load_annotations(self) -> Dict:
        """Load existing annotations or create new structure"""
        if os.path.exists(self.annotations_file):
            with open(self.annotations_file, 'r') as f:
                return json.load(f)
        else:
            return {
                "sequences": [],
                "actions": ["none", "picking_up", "putting_back"],
                "metadata": {
                    "total_frames": 0,
                    "annotated_sequences": 0
                }
            }
    
    def save_annotations(self):
        """Save annotations to file"""
        with open(self.annotations_file, 'w') as f:
            json.dump(self.annotations, f, indent=2)
        print(f"Annotations saved to {self.annotations_file}")
    
    def annotate_sequence(self, start_frame: int, end_frame: int, action: str, item_name: str = "item"):
        """Annotate a sequence of frames with an action"""
        sequence = {
            "start_frame": start_frame,
            "end_frame": end_frame,
            "action": action,
            "item_name": item_name,
            "frame_files": self.frame_files[start_frame:end_frame+1]
        }
        self.annotations["sequences"].append(sequence)
        self.annotations["metadata"]["annotated_sequences"] += 1
        print(f"Added sequence: frames {start_frame}-{end_frame}, action: {action}")
    
    def interactive_annotation(self):
        """Interactive annotation tool with OpenCV"""
        print("=== Action Annotation Tool ===")
        print("Controls:")
        print("- 'n': Next frame")
        print("- 'p': Previous frame")
        print("- 's': Mark start of action sequence")
        print("- 'e': Mark end of action sequence")
        print("- '1': Label current sequence as 'picking_up'")
        print("- '2': Label current sequence as 'putting_back'")
        print("- '0': Label current sequence as 'none'")
        print("- 'q': Quit and save")
        print("- 'h': Show help")
        
        start_frame = None
        current_action = None
        
        while self.current_frame_idx < len(self.frame_files):
            frame_file = self.frame_files[self.current_frame_idx]
            frame_path = os.path.join(self.frames_dir, frame_file)
            frame = cv2.imread(frame_path)
            
            if frame is None:
                print(f"Could not load frame: {frame_path}")
                self.current_frame_idx += 1
                continue
            
            # Resize frame for display
            height, width = frame.shape[:2]
            if width > 800:
                scale = 800 / width
                new_width = int(width * scale)
                new_height = int(height * scale)
                frame = cv2.resize(frame, (new_width, new_height))
            
            # Add frame info overlay
            info_text = f"Frame: {self.current_frame_idx}/{len(self.frame_files)-1} | File: {frame_file}"
            if start_frame is not None:
                info_text += f" | Sequence start: {start_frame}"
            
            cv2.putText(frame, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow('Action Annotation Tool', frame)
            
            key = cv2.waitKey(0) & 0xFF
            
            if key == ord('n'):  # Next frame
                self.current_frame_idx = min(self.current_frame_idx + 1, len(self.frame_files) - 1)
            elif key == ord('p'):  # Previous frame
                self.current_frame_idx = max(self.current_frame_idx - 1, 0)
            elif key == ord('s'):  # Start sequence
                start_frame = self.current_frame_idx
                print(f"Sequence start marked at frame {start_frame}")
            elif key == ord('e'):  # End sequence
                if start_frame is not None:
                    end_frame = self.current_frame_idx
                    print(f"Sequence end marked at frame {end_frame}")
                    print("Select action: 1=picking_up, 2=putting_back, 0=none")
                else:
                    print("Please mark start frame first (press 's')")
            elif key == ord('1'):  # Picking up
                if start_frame is not None:
                    end_frame = self.current_frame_idx
                    self.annotate_sequence(start_frame, end_frame, "picking_up")
                    start_frame = None
                else:
                    print("Please mark start and end frames first")
            elif key == ord('2'):  # Putting back
                if start_frame is not None:
                    end_frame = self.current_frame_idx
                    self.annotate_sequence(start_frame, end_frame, "putting_back")
                    start_frame = None
                else:
                    print("Please mark start and end frames first")
            elif key == ord('0'):  # None action
                if start_frame is not None:
                    end_frame = self.current_frame_idx
                    self.annotate_sequence(start_frame, end_frame, "none")
                    start_frame = None
                else:
                    print("Please mark start and end frames first")
            elif key == ord('h'):  # Help
                print("\nControls:")
                print("- 'n': Next frame")
                print("- 'p': Previous frame")
                print("- 's': Mark start of action sequence")
                print("- 'e': Mark end of action sequence")
                print("- '1': Label current sequence as 'picking_up'")
                print("- '2': Label current sequence as 'putting_back'")
                print("- '0': Label current sequence as 'none'")
                print("- 'q': Quit and save")
                print("- 'h': Show help\n")
            elif key == ord('q'):  # Quit
                break
        
        cv2.destroyAllWindows()
        self.save_annotations()
        print(f"Annotation complete. Total sequences: {len(self.annotations['sequences'])}")

def main():
    parser = argparse.ArgumentParser(description='Annotate action sequences in video frames')
    parser.add_argument('--frames_dir', default='raw_frames', help='Directory containing frames')
    parser.add_argument('--annotations_file', default='action_annotations.json', help='Output annotations file')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.frames_dir):
        print(f"Error: Frames directory '{args.frames_dir}' does not exist")
        return
    
    annotator = ActionAnnotator(args.frames_dir, args.annotations_file)
    annotator.interactive_annotation()

if __name__ == "__main__":
    main()