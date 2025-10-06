#!/usr/bin/env python3

"""
Headless Action Annotation Tool for Servers
Works without GUI/display - uses text-based interface
"""

import json
import os
import argparse
from typing import Dict, List

class HeadlessActionAnnotator:
    def __init__(self, frames_dir: str, annotations_file: str):
        self.frames_dir = frames_dir
        self.annotations_file = annotations_file
        self.annotations = self.load_annotations()
        
        # Get list of frame files
        self.frame_files = sorted([f for f in os.listdir(frames_dir) if f.endswith('.jpg')])
        self.total_frames = len(self.frame_files)
        
        if self.total_frames == 0:
            print(f"❌ No .jpg files found in {frames_dir}")
            return
        
        print(f"✅ Found {self.total_frames} frames to annotate")
        self.current_frame = 0
        self.current_sequence = None
        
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
        self.annotations["metadata"]["total_frames"] = self.total_frames
        self.annotations["metadata"]["annotated_sequences"] = len(self.annotations["sequences"])
        
        with open(self.annotations_file, 'w') as f:
            json.dump(self.annotations, f, indent=2)
        print(f"✅ Annotations saved to {self.annotations_file}")
    
    def show_frame_info(self):
        """Show current frame information"""
        frame_file = self.frame_files[self.current_frame]
        frame_path = os.path.join(self.frames_dir, frame_file)
        
        # Get file size for reference
        try:
            file_size = os.path.getsize(frame_path)
            size_kb = file_size / 1024
        except:
            size_kb = 0
        
        print(f"\n" + "="*60)
        print(f"Frame {self.current_frame + 1}/{self.total_frames}")
        print(f"File: {frame_file}")
        print(f"Size: {size_kb:.1f} KB")
        
        if self.current_sequence:
            print(f"🎬 RECORDING SEQUENCE: Frame {self.current_sequence['start']} → {self.current_frame}")
        
        print("="*60)
    
    def show_help(self):
        """Show help menu"""
        print("\n" + "🎯 ANNOTATION COMMANDS" + "="*40)
        print("Navigation:")
        print("  n/ENTER - Next frame")
        print("  p       - Previous frame")
        print("  g       - Go to specific frame number")
        print("  j       - Jump forward 10 frames")
        print("  k       - Jump backward 10 frames")
        print()
        print("Sequence Annotation:")
        print("  s       - Start marking action sequence")
        print("  e       - End sequence and choose action")
        print("  c       - Cancel current sequence")
        print()
        print("Actions:")
        print("  1       - Label completed sequence as 'picking_up'")
        print("  2       - Label completed sequence as 'putting_back'")
        print("  0       - Label completed sequence as 'none'")
        print()
        print("Other:")
        print("  l       - List existing annotations")
        print("  d       - Delete last annotation")
        print("  h/?     - Show this help")
        print("  q       - Quit and save")
        print("="*58)
    
    def list_annotations(self):
        """List existing annotations"""
        if not self.annotations["sequences"]:
            print("📝 No annotations yet")
            return
        
        print(f"\n📝 Current Annotations ({len(self.annotations['sequences'])})")
        print("-" * 50)
        for i, seq in enumerate(self.annotations["sequences"]):
            start = seq["start_frame"]
            end = seq["end_frame"]
            action = seq["action"]
            duration = end - start + 1
            print(f"{i+1:2d}. Frames {start:4d}-{end:4d} ({duration:2d}f) → {action}")
    
    def delete_last_annotation(self):
        """Delete the last annotation"""
        if self.annotations["sequences"]:
            deleted = self.annotations["sequences"].pop()
            print(f"🗑️  Deleted: Frames {deleted['start_frame']}-{deleted['end_frame']} ({deleted['action']})")
        else:
            print("❌ No annotations to delete")
    
    def go_to_frame(self):
        """Go to specific frame number"""
        try:
            frame_num = int(input(f"Enter frame number (1-{self.total_frames}): "))
            if 1 <= frame_num <= self.total_frames:
                self.current_frame = frame_num - 1
                print(f"✅ Moved to frame {frame_num}")
            else:
                print(f"❌ Invalid frame number. Use 1-{self.total_frames}")
        except ValueError:
            print("❌ Please enter a valid number")
    
    def start_sequence(self):
        """Start marking a sequence"""
        if self.current_sequence:
            print("❌ Already recording a sequence. End it first with 'e' or cancel with 'c'")
            return
        
        self.current_sequence = {
            "start": self.current_frame,
            "start_frame": self.current_frame
        }
        print(f"🎬 Started sequence at frame {self.current_frame + 1}")
    
    def end_sequence(self):
        """End sequence and prompt for action"""
        if not self.current_sequence:
            print("❌ No active sequence to end. Start one first with 's'")
            return
        
        if self.current_frame < self.current_sequence["start"]:
            print("❌ End frame must be after start frame")
            return
        
        print(f"\n🎬 Sequence: Frames {self.current_sequence['start'] + 1} → {self.current_frame + 1}")
        print("Choose action:")
        print("  1 - picking_up")
        print("  2 - putting_back") 
        print("  0 - none")
        print("  c - cancel")
        
        while True:
            choice = input("Action (1/2/0/c): ").strip()
            if choice == "1":
                action = "picking_up"
                break
            elif choice == "2":
                action = "putting_back"
                break
            elif choice == "0":
                action = "none"
                break
            elif choice.lower() == "c":
                print("❌ Sequence cancelled")
                self.current_sequence = None
                return
            else:
                print("Please enter 1, 2, 0, or c")
        
        # Save the sequence
        sequence = {
            "start_frame": self.current_sequence["start"],
            "end_frame": self.current_frame,
            "action": action,
            "item_name": "item"
        }
        
        self.annotations["sequences"].append(sequence)
        duration = self.current_frame - self.current_sequence["start"] + 1
        print(f"✅ Saved: {action} sequence ({duration} frames)")
        self.current_sequence = None
    
    def cancel_sequence(self):
        """Cancel current sequence"""
        if self.current_sequence:
            print("❌ Sequence cancelled")
            self.current_sequence = None
        else:
            print("❌ No active sequence to cancel")
    
    def run(self):
        """Main annotation loop"""
        if self.total_frames == 0:
            return
        
        print("\n🎬 HEADLESS ANNOTATION TOOL")
        print("="*60)
        print("This tool works without GUI - perfect for servers!")
        print("You'll navigate through frames and mark action sequences.")
        print("Type 'h' for help, 'q' to quit")
        
        self.show_frame_info()
        
        while True:
            command = input(f"\n[Frame {self.current_frame + 1}/{self.total_frames}] Command: ").strip().lower()
            
            if command in ['n', '']:  # Next frame (Enter also works)
                if self.current_frame < self.total_frames - 1:
                    self.current_frame += 1
                else:
                    print("❌ Already at last frame")
                self.show_frame_info()
                
            elif command == 'p':  # Previous frame
                if self.current_frame > 0:
                    self.current_frame -= 1
                else:
                    print("❌ Already at first frame")
                self.show_frame_info()
                
            elif command == 'j':  # Jump forward
                self.current_frame = min(self.current_frame + 10, self.total_frames - 1)
                self.show_frame_info()
                
            elif command == 'k':  # Jump backward
                self.current_frame = max(self.current_frame - 10, 0)
                self.show_frame_info()
                
            elif command == 'g':  # Go to frame
                self.go_to_frame()
                self.show_frame_info()
                
            elif command == 's':  # Start sequence
                self.start_sequence()
                
            elif command == 'e':  # End sequence
                self.end_sequence()
                
            elif command == 'c':  # Cancel sequence
                self.cancel_sequence()
                
            elif command == 'l':  # List annotations
                self.list_annotations()
                
            elif command == 'd':  # Delete last
                self.delete_last_annotation()
                
            elif command in ['h', '?']:  # Help
                self.show_help()
                
            elif command == 'q':  # Quit
                if self.current_sequence:
                    save_partial = input("Save partial sequence before quitting? (y/n): ").lower() == 'y'
                    if save_partial:
                        self.end_sequence()
                    else:
                        self.current_sequence = None
                
                self.save_annotations()
                print(f"\n🎉 Annotation complete!")
                print(f"📊 Total sequences annotated: {len(self.annotations['sequences'])}")
                break
                
            else:
                print(f"❌ Unknown command: {command}. Type 'h' for help")

def main():
    parser = argparse.ArgumentParser(description='Headless action annotation tool')
    parser.add_argument('--frames_dir', required=True, help='Directory containing frame images')
    parser.add_argument('--annotations_file', required=True, help='Output annotations file')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.frames_dir):
        print(f"❌ Frames directory not found: {args.frames_dir}")
        return 1
    
    annotator = HeadlessActionAnnotator(args.frames_dir, args.annotations_file)
    annotator.run()
    
    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())