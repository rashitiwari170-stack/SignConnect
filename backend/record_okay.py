
import cv2
import time
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SAVE_DIR = BASE_DIR / "dataset" / "videos" / "okay"
SAVE_DIR.mkdir(parents=True, exist_ok=True)

# Count only our self-recorded OKAY videos
existing = list(SAVE_DIR.glob("self_okay_*.mp4"))
video_number = len(existing) + 1

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera could not start!")
    exit()

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

print("OKAY Gesture Recording")
print("SPACE = Record 5 seconds")
print("Q = Exit")

while video_number <= 40:
    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.flip(frame, 1)

    cv2.putText(
        frame, f"OKAY - Video {video_number}/40",
        (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
        0.8, (0, 255, 0), 2
    )

    cv2.putText(
        frame, "SPACE = Record | Q = Exit",
        (20, 80), cv2.FONT_HERSHEY_SIMPLEX,
        0.6, (255, 255, 255), 2
    )

    cv2.imshow("SignConnect - OKAY Recording", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break

    if key == 32:
        filename = SAVE_DIR / f"self_okay_{video_number:03d}.mp4"

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(
            str(filename), fourcc, 20.0, (width, height)
        )

        start_time = time.time()

        while time.time() - start_time < 5:
            ret, frame = cap.read()

            if not ret:
                break

            frame = cv2.flip(frame, 1)
            writer.write(frame)

            remaining = max(0, 5 - int(time.time() - start_time))

            cv2.putText(
                frame, f"Recording: {remaining}s",
                (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 0, 255), 2
            )

            cv2.imshow("SignConnect - OKAY Recording", frame)
            cv2.waitKey(1)

        writer.release()

        print(f"Saved video {video_number}/40")
        video_number += 1

cap.release()
cv2.destroyAllWindows()
print("Recording session ended!")
