"""
This script will save a stream from the printer camera.

It requires an active connection to the printer while it is printing, and will
reconnect if the connection times out.
"""

from bambu_connect import BambuClient
from dotenv import load_dotenv
import cv2
import numpy as np
import argparse
import time
import signal

load_dotenv()

import datetime

# Printer parameters. Update these to match your printer!
access_code = '886261d8'
serial = '01P09A3A1100211'

fps = 120  # frames per second for the output video

num_frames = 0
video_writer = None
stop_flag = False
args = None

def save_latest_frame(img_bytes):
    """Append incoming JPEG frame to the video file."""

    global video_writer, num_frames, stop_flag
    
    if stop_flag:
        return

    # Decode JPEG bytes into an OpenCV image
    np_arr = np.frombuffer(img_bytes, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if frame is None:
        print("⚠️ Failed to decode frame")
        return

    # Initialize video writer if not done yet
    if video_writer is None:
        h, w, _ = frame.shape
        frame_size = (w, h)
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        video_writer = cv2.VideoWriter(args.output, fourcc, fps, frame_size)
        print(f"🎥 Started recording video: {args.output} ({w}x{h} @ {fps}fps)")

    # Write frame to video
    video_writer.write(frame)
    num_frames += 1

    # Get the current date and time as a datetime object
    now = datetime.datetime.now()

    # Format the datetime object into a readable string
    # Example format: 'Monday, February 08, 2026, 02:31:00 AM'
    human_readable_time = now.strftime('%A, %B %d, %Y, %I:%M:%S %p')
    print(f'\rLast Frame: {num_frames} received at {human_readable_time}', end='', flush=True)


def handle_exit(signum, frame):
    """Signal handler to stop the camera and save the video."""
    global stop_flag
    print(f"\n⚡ Received signal {signum}, stopping capture...")
    stop_flag = True


def main():
    global video_writer, args, num_frames, stop_flag

    parser = argparse.ArgumentParser(description="Capture Bambu P1S camera stream to video.")
    parser.add_argument("--duration", type=int, required=True,
                        help="Duration in seconds to record before stopping.")
    parser.add_argument("--output", type=str, required=True,
                        help="Output video file path (e.g., timelapse.mp4).")
    parser.add_argument("--ip", type=str, required=True,
                        help="IP of the printer.")
    args = parser.parse_args()

    bambu_client = BambuClient(args.ip, access_code, serial)

    # Set up signal handlers
    signal.signal(signal.SIGINT, handle_exit)   # Ctrl+C
    signal.signal(signal.SIGTERM, handle_exit)  # Termination

    try:
        print("Starting camera stream...")
        bambu_client.start_camera_stream(save_latest_frame)

        start_time = time.time()
        while True:
            elapsed = time.time() - start_time
            if not bambu_client.cameraClient.is_alive():
                print('Thread died, restarting')
                bambu_client.start_camera_stream(save_latest_frame)
            if stop_flag:
                print("Stopping due to signal...")
                break
            if elapsed >= args.duration:
                print(f"⏱ Duration reached ({args.duration} seconds), stopping capture.")
                stop_flag = True
                break
            time.sleep(0.1)

    finally:
        if video_writer is not None:
            video_writer.release()
            print(f"✅ Video saved as: {args.output} with {num_frames} frames.")
        if bambu_client is not None:
            bambu_client.stop_camera_stream()
        print("Camera stream stopped.")


if __name__ == "__main__":
    main()

