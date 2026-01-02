from reachy_mini import ReachyMini
import subprocess
import os
import time

print("Connecting to robot...")
# Connect to robot (without camera to avoid permission issues)
with ReachyMini(media_backend='default_no_video') as mini:
    print("\nRobot connected!")
    print("Type text for the robot to speak (or 'quit' to exit)")

    while True:
        text = input("\nEnter text: ")

        if text.lower() == 'quit':
            break

        # Generate audio file using macOS 'say' command
        temp_file = f"/tmp/reachy_speech_{int(time.time())}.aiff"

        print(f"Speaking: '{text}'...")

        # Use macOS built-in TTS (say command) to generate audio
        subprocess.run(['say', '-o', temp_file, text], check=True)

        # Play via robot
        mini.media.play_sound(temp_file)

        # Wait for playback and cleanup
        time.sleep(len(text.split()) + 1)  # Rough estimate of speech duration
        if os.path.exists(temp_file):
            os.remove(temp_file)

    print("\nGoodbye!")
