
import cv2
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SAVE_DIR = BASE_DIR / "dataset" / "videos" / "thank_you"

SAVE_DIR.mkdir(parents=True, exist_ok=True)

TOTAL_VIDEOS = 20
RECORD_SECONDS = 5
FPS = 30

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera could not start!")
    exit()

try:
    for hand in ["left", "right"]:

        existing = list(SAVE_DIR.glob(f"self_{hand}_thank_you_*.mp4"))
        video_number = len(existing) + 1

        print(f"\nRecording {hand.upper()} hand THANK YOU")

        while video_number <= TOTAL_VIDEOS:

            ret, frame = cap.read()

            if not ret:
                break

            frame = cv2.flip(frame, 1)

            cv2.putText(
                frame,
                f"{hand.upper()} THANK YOU: {video_number}/{TOTAL_VIDEOS}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                "Press SPACE to record, Q to quit",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            cv2.imshow("SignConnect THANK YOU Recorder", frame)

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            if key == 32:

                filename = SAVE_DIR / (
                    f"self_{hand}_thank_you_{video_number:03d}.mp4"
                )

                height, width = frame.shape[:2]

                writer = cv2.VideoWriter(
                    str(filename),
                    cv2.VideoWriter_fourcc(*"mp4v"),
                    FPS,
                    (width, height)
                )

                if not writer.isOpened():
                    print("Video writer failed!")
                    break

                print("Recording:", filename.name)

                start_time = time.time()

                while time.time() - start_time < RECORD_SECONDS:

                    success, frame = cap.read()

                    if not success:
                        break

                    frame = cv2.flip(frame, 1)

                    cv2.putText(
                        frame,
                        f"RECORDING {hand.upper()} THANK YOU",
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 0, 255),
                        2
                    )

                    writer.write(frame)
                    cv2.imshow("SignConnect THANK YOU Recorder", frame)

                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break

                writer.release()

                if filename.exists() and filename.stat().st_size > 0:
                    print("Saved:", filename.name)
                    video_number += 1
                else:
                    print("Recording failed!")

        if video_number <= TOTAL_VIDEOS:
            print(f"{hand.upper()} recording incomplete.")
            break

finally:
    cap.release()
    cv2.destroyAllWindows()

print("THANK YOU recording session ended!")
