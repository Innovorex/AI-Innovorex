
import cv2
import os

def extract_frames(video_path, output_folder):
    # Create the output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Open the video file
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"Error: Could not open video file {video_path}")
        return

    frame_count = 0
    print(f"Extracting frames from {video_path}...")

    while True:
        ret, frame = cap.read()

        # If frames are not read correctly, we have reached the end of the video
        if not ret:
            break

        # Save frame as JPEG file
        frame_filename = os.path.join(output_folder, f"frame_{frame_count:06d}.jpg")
        cv2.imwrite(frame_filename, frame)

        frame_count += 1

        # Optional: Print progress
        if frame_count % 100 == 0:
            print(f"Processed {frame_count} frames.")

    cap.release()
    print(f"Finished extracting {frame_count} frames to {output_folder}")

if __name__ == "__main__":
    # --- User Input ---
    # IMPORTANT: Replace these with your actual video path and desired output folder
    # Example: video_file = "/home/alluri/Videos/my_supermarket_video.mp4"
    # Example: output_dir = "/media/alluri/FE567169567123951/Retail_Ai/retail_tracking_system/dataset/raw_frames"

    video_file = input("Enter the full path to your video file (e.g., /path/to/video.mp4): ")
    output_dir = input("Enter the full path to the output directory for frames (e.g., /path/to/frames_output): ")

    extract_frames(video_file, output_dir)
