# import cv2
# from reachy_mini import ReachyMini
# from ultralytics import YOLO
# model = YOLO('/Users/nandinilreddy/Desktop/Sukks/object_finder/yolov8n.pt') 

# try:
#     with ReachyMini() as mini:
#         print("Reachy is connected and YOLO is ready!")

#         while True:
#             frame = mini.media.get_frame()
            
#             if frame is not None:
#                 results = model(frame, stream=True, conf=0.5) 

#                 for r in results:
#                     annotated_frame = r.plot()
                    
#                 cv2.imshow('Reachy YOLO Vision', annotated_frame)
            
#             if cv2.waitKey(1) & 0xFF == ord('q'):
#                 break

# except Exception as e:
#     print(f"Error: {e}")

# finally:
#     cv2.destroyAllWindows()
    
# yolov-11
import cv2
import torch
from reachy_mini import ReachyMini
from ultralytics import YOLO

# 1. Load the latest YOLO11 Medium model
# This will auto-download 'yolo11m.pt' on the first run
model = YOLO('yolo11m.pt')

# 2. Set the device to 'mps' for Apple Silicon GPU acceleration
# If you are on an older Intel Mac, this will automatically fall back to CPU
device = 'mps' if torch.backends.mps.is_available() else 'cpu'
model.to(device)

# 3. Filter out 'person' (ID 0 in COCO dataset)
# We get all IDs except 0
all_classes = model.names
target_ids = [id for id, name in all_classes.items() if name != 'person']

print(f"Starting Reachy Vision using {device.upper()} acceleration...")
print("Filtering out 'person' detections.")

try:
    # Use the context manager to ensure camera handles are released correctly
    with ReachyMini() as mini:
        while True:
            # Grab frame from the unified media interface
            frame = mini.media.get_frame()
            
            if frame is not None:
                # Run inference
                # classes=target_ids tells YOLO to ignore humans
                # persist=True helps maintain tracking IDs between frames
                results = model.predict(
                    source=frame, 
                    device=device, 
                    classes=target_ids, 
                    conf=0.4, 
                    stream=True,
                    verbose=False
                )

                # Process results and draw annotations
                # We show the original frame if nothing is detected
                annotated_frame = frame.copy()
                for r in results:
                    annotated_frame = r.plot()
                
                # Display the live feed
                cv2.imshow('Reachy Pro Vision (YOLO11m)', annotated_frame)
            
            # Press 'q' on the image window to quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

except Exception as e:
    print(f"Error: {e}")

finally:
    cv2.destroyAllWindows()
    print("Vision system shut down.")