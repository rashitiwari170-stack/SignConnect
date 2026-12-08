
import cv2
import os
import time

# Project folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Save videos in dataset/videos/sorry
SAVE_DIR = os.path.join(BASE_DIR, "dataset", "videos", "sorry")
os.makedirs(SAVE_DIR, exist_ok=True)

# Find next available sample number
existing = [
    f for f in os.listdir(SAVE_DIR)
    if f.startswith("sorry_") and f.endswith(".mp4")
]

numbers = []
for f in existing:
    try:
        numbers.append(int(f.replace("sorry_", "").replace(".mp4", "")))
    except ValueError:
        pass

sample_number = max(numbers, default=0) + 1

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera could not start!")
    exit()

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

recording = False
writer = None
start_time = 0
duration = 5

print("Camera started!")
print("Press S to record a sample.")
print("Press Q to quit.")

while True:
    success, frame = cap.read()

    if not success:
        print("Camera frame not received!")
        break

    frame = cv2.flip(frame, 1)

    if recording:
        writer.write(frame)
        remaining = max(0, duration - int(time.time() - start_time))

        cv2.putText(
            frame, f"RECORDING: {remaining}s",
            (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
            1, (0, 0, 255), 2
        )

        if time.time() - start_time >= duration:
            writer.release()
            writer = None
            recording = False
            print(f"Saved sample: sorry_{sample_number:03d}.mp4")
            sample_number += 1

    else:
        cv2.putText(
            frame, "Press S to record 5 seconds",
            (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (0, 255, 0), 2
        )

    cv2.imshow("Sorry Sample Recorder", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("s") and not recording:
        filename = f"sorry_{sample_number:03d}.mp4"
        filepath = os.path.join(SAVE_DIR, filename)

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(
            filepath, fourcc, 20.0, (width, height)
        )

        if not writer.isOpened():
            print("Could not create video file!")
            writer.release()
            writer = None
            continue

        recording = True
        start_time = time.time()
        print(f"Recording {filename}...")

    elif key == ord("q"):
        break

if writer is not None:
    writer.release()

cap.release()
cv2.destroyAllWindows()

print("Recorder closed.")
