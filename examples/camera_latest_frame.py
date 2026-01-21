"""
This script is a test script to view the latest printer camera image.

It will save the latest frame in your tmp folder.
"""

from bambu_connect import BambuClient
from dotenv import load_dotenv
import os

load_dotenv()

# Printer parameters. Update these to match your printer!
hostname = '192.168.0.128'
access_code = '95829973'
serial = '01P09A3A1100211'
output_file = "/tmp/latest_frame.jpg"


def save_latest_frame(img):
    """Save the latest frame to a file."""
    with open(output_file, "wb") as f:
        f.write(img)


def main():
    bambu_client = BambuClient(hostname, access_code, serial)

    try:
        print("Starting camera stream...")
        bambu_client.start_camera_stream(save_latest_frame)

        # Run indefinitely until manually stopped
        input("Press Enter to stop the stream...\n")
    finally:
        bambu_client.stop_camera_stream()
        print("Camera stream stopped.")


if __name__ == "__main__":
    main()