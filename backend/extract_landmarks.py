
import os
import cv2
import pandas as pd
import mediapipe as mp
from tqdm import tqdm

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

VIDEO_DIR = BASE_DIR / "dataset" / "videos"
OUTPUT_DIR = BASE_DIR / "dataset" / "landmarks"
CSV_PATH = OUTPUT_DIR / "landmarks.csv"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load existing landmarks so they are not lost
if os.path.exists(CSV_PATH):
    old_df = pd.read_csv(CSV_PATH)
    processed_videos = set(old_df["video"].astype(str))
else:
    old_df = pd.DataFrame()
    processed_videos = set()

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

model_path = str(BASE_DIR / "model" / "hand_landmarker.task")

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=model_path),
    running_mode=RunningMode.VIDEO,
    num_hands=2
)

new_rows = []
timestamp_ms = 0

with HandLandmarker.create_from_options(options) as landmarker:

    for gesture in sorted(os.listdir(VIDEO_DIR)):
        gesture_path = os.path.join(VIDEO_DIR, gesture)

        if not os.path.isdir(gesture_path):
            continue

        for filename in tqdm(sorted(os.listdir(gesture_path)), desc=gesture):

            if not filename.lower().endswith((".mp4", ".mov", ".avi")):
                continue

            # Skip videos already processed
            if filename in processed_videos:
                continue

            video_path = os.path.join(gesture_path, filename)
            cap = cv2.VideoCapture(video_path)
            frame_no = 0

            while cap.isOpened():
                success, frame = cap.read()

                if not success:
                    break

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                mp_image = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=rgb
                )

                timestamp_ms += 33

                result = landmarker.detect_for_video(
                    mp_image, timestamp_ms
                )

                if result.hand_landmarks:
                    features = []

                    for hand in result.hand_landmarks:
                        for point in hand:
                            features.extend([
                                point.x, point.y, point.z
                            ])

                    features = features[:126]
                    features += [0.0] * (126 - len(features))

                    new_rows.append({
                        "gesture": gesture,
                        "video": filename,
                        "frame": frame_no,
                        **{
                            f"f{i}": value
                            for i, value in enumerate(features)
                        }
                    })

                frame_no += 1

            cap.release()

            print("Processed:", filename)

new_df = pd.DataFrame(new_rows)

if not new_df.empty:
    final_df = pd.concat([old_df, new_df], ignore_index=True)
    final_df = final_df.drop_duplicates(
        subset=["gesture", "video", "frame"]
    )
    final_df.to_csv(CSV_PATH, index=False)
else:
    final_df = old_df
    print("No new videos found to process.")

print("\nLandmark extraction completed!")
print("New frames:", len(new_df))
print("Total frames:", len(final_df))
