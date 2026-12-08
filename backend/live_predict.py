
import cv2
import mediapipe as mp
import numpy as np
import joblib
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "model"

# Load trained model and label encoder
model = joblib.load(MODEL_DIR / "signconnect_model.pkl")
encoder = joblib.load(MODEL_DIR / "label_encoder.pkl")

print("AI Model loaded successfully!")
print("Model expects features:", model.n_features_in_)

# MediaPipe Hand Landmarker setup
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=str(MODEL_DIR / "hand_landmarker.task")
    ),
    running_mode=RunningMode.VIDEO,
    num_hands=2
)

# Start camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera could not start!")
    exit()

print("Camera started successfully!")
print("Press Q to close the camera.")

timestamp_ms = 0

try:
    with HandLandmarker.create_from_options(options) as landmarker:

        while True:
            success, frame = cap.read()

            if not success:
                print("Unable to read camera frame.")
                break

            frame = cv2.flip(frame, 1)

            rgb_frame = cv2.cvtColor(
                frame, cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            timestamp_ms += 33

            result = landmarker.detect_for_video(
                mp_image, timestamp_ms
            )

            gesture = "NO SIGN"
            confidence = 0.0

            if result.hand_landmarks:

                features = []

                # Extract hand landmarks
                for hand in result.hand_landmarks:

                    for point in hand:
                        features.extend([
                            point.x,
                            point.y,
                            point.z
                        ])

                        x = int(point.x * frame.shape[1])
                        y = int(point.y * frame.shape[0])

                        cv2.circle(
                            frame,
                            (x, y),
                            4,
                            (0, 255, 0),
                            -1
                        )

                # Prepare exactly the number of features
                # expected by the trained model
                expected_features = model.n_features_in_

                features = features[:expected_features]

                if len(features) < expected_features:
                    features.extend(
                        [0.0] * (expected_features - len(features))
                    )

                input_data = np.array(
                    features, dtype=np.float32
                ).reshape(1, -1)

                # Predict gesture
                probabilities = model.predict_proba(input_data)[0]

                best_index = int(np.argmax(probabilities))
                confidence = float(probabilities[best_index]) * 100

                if confidence >= 85:
                    predicted_label = model.classes_[best_index]

                    gesture = encoder.inverse_transform(
                        [int(predicted_label)]
                    )[0].upper()
                else:
                    gesture = "NO SIGN"

            # Display gesture
            cv2.putText(
                frame,
                f"Sign: {gesture}",
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            # Display confidence
            cv2.putText(
                frame,
                f"Confidence: {confidence:.1f}%",
                (20, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            cv2.imshow(
                "SignConnect Live Prediction",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

finally:
    cap.release()
    cv2.destroyAllWindows()
    print("Camera closed successfully!")
