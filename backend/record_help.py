import cv2
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SAVE_DIR = BASE_DIR / "dataset" / "videos" / "help"
SAVE_DIR.mkdir(parents=True, exist_ok=True)

existing = list(SAVE_DIR.glob("self_help_*.mp4"))
video_number = len(existing) + 1

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera open nahi hua!")
    exit()

print("HELP Recording")
print("SPACE = Record 5 seconds")
print("Q = Exit")

while video_number <= 40:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    cv2.putText(frame, f"Video: {video_number}/40",
                (20, 50), cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 255, 0), 2)
    cv2.putText(frame, "Press SPACE to record",
                (20, 90), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (255, 255, 255), 2)

    cv2.imshow("HELP Recording", frame)
    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        break

    if key == ord(' '):
        filename = SAVE_DIR / f"self_help_{video_number:03d}.mp4"

        height, width = frame.shape[:2]
        writer = cv2.VideoWriter(
            str(filename),
            cv2.VideoWriter_fourcc(*"mp4v"),
            20,
            (width, height)
        )

        start_time = time.time()

        while time.time() - start_time < 5:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            writer.write(frame)

            remaining = max(0, 5 - int(time.time() - start_time))
            cv2.putText(frame, f"Recording: {remaining}s",
                        (20, 50), cv2.FONT_HERSHEY_SIMPLEX,
                        1, (0, 0, 255), 2)

            cv2.imshow("HELP Recording", frame)
            cv2.waitKey(1)

        writer.release()
        print(f"Saved video {video_number}/40")
        video_number += 1

cap.release()
cv2.destroyAllWindows()

print("Recording session ended!")