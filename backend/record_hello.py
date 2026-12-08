
import cv2
import time
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SAVE_DIR = BASE_DIR / "dataset" / "videos" / "hello"

SAVE_DIR.mkdir(parents=True, exist_ok=True)

# Recording settings
TOTAL_VIDEOS = 40
RECORD_SECONDS = 5
FPS = 30

# Count only RIGHT-hand recordings
existing_files = list(SAVE_DIR.glob("right_hello_*.mp4"))
video_number = len(existing_files) + 1

# Start camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera could not start!")
    exit()

print("SignConnect RIGHT-HAND HELLO Recorder")
print("Press SPACE to start recording")
print("Press Q to quit")

try:
    while video_number <= TOTAL_VIDEOS:

        ret, frame = cap.read()

        if not ret:
            print("Camera frame not received!")
            break

        frame = cv2.flip(frame, 1)

        cv2.putText(
            frame,
            f"RIGHT HELLO Video: {video_number}/{TOTAL_VIDEOS}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            "Press SPACE to record",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.imshow("SignConnect RIGHT HELLO Recorder", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        if key == 32:

            filename = SAVE_DIR / f"right_hello_{video_number:03d}.mp4"

            height, width = frame.shape[:2]

            fourcc = cv2.VideoWriter_fourcc(*"mp4v")

            writer = cv2.VideoWriter(
                str(filename),
                fourcc,
                FPS,
                (width, height)
            )

            if not writer.isOpened():
                print("Video writer could not start!")
                break

            print(f"Recording video {video_number}/{TOTAL_VIDEOS}")

            start_time = time.time()

            while time.time() - start_time < RECORD_SECONDS:

                success, frame = cap.read()

                if not success:
                    break

                frame = cv2.flip(frame, 1)

                cv2.putText(
                    frame,
                    "RECORDING RIGHT HELLO",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2
                )

                writer.write(frame)

                cv2.imshow(
                    "SignConnect RIGHT HELLO Recorder",
                    frame
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

            writer.release()

            if filename.exists() and filename.stat().st_size > 0:
                print("Saved:", filename.name)
                video_number += 1
            else:
                print("Recording failed!")

            if cv2.waitKey(500) & 0xFF == ord("q"):
                break

    print("Right-hand HELLO recording session finished!")

finally:
    cap.release()
    cv2.destroyAllWindows()
