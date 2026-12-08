
import base64
import cv2
import numpy as np
import joblib
import mediapipe as mp
import traceback

from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR.parent / "model"

# Load trained model
model = joblib.load(MODEL_DIR / "signconnect_model_new.pkl")
encoder = joblib.load(MODEL_DIR / "label_encoder_new.pkl")

# MediaPipe setup
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=str(MODEL_DIR / "hand_landmarker.task")
    ),
    running_mode=RunningMode.IMAGE,
    num_hands=2
)

app = Flask(__name__)
CORS(app)

landmarker = HandLandmarker.create_from_options(options)


@app.route("/")
def home():
    return jsonify({"message": "SignConnect AI API is Running!"})


@app.route("/predict", methods=["POST"])
def predict():
    gesture = "NO SIGN"
    confidence = 0.0
    try:
        data = request.get_json()
        image_data = data["image"].split(",")[-1]

        image_bytes = base64.b64decode(image_data)
        image_array = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if frame is None:
            return jsonify({"error": "Invalid image"}), 400

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        result = landmarker.detect(mp_image)
       # print("AI PREDICTION:", gesture, confidence)

        if not result.hand_landmarks:
            return jsonify({
                "gesture": "NO SIGN",
                "confidence": 0.0
            })

        features = []

        for hand in result.hand_landmarks:
            for point in hand:
                features.extend([point.x, point.y, point.z])

        expected = model.n_features_in_
        features = features[:expected]
        features += [0.0] * (expected - len(features))

        input_data = np.array(
            features, dtype=np.float32
        ).reshape(1, -1)

        probabilities = model.predict_proba(input_data)[0]
        best_index = int(np.argmax(probabilities))
        confidence = float(probabilities[best_index] * 100)

        if confidence >= 85:
            predicted_label = model.classes_[best_index]
            gesture = encoder.inverse_transform(
                [int(predicted_label)]
            )[0].upper()
        else:
            gesture = "NO SIGN"
            print("AI PREDICTION:", gesture, confidence)

        return jsonify({
            "gesture": gesture,
            "confidence": round(confidence, 2)
        })

    except Exception as error:
        print("PREDICT ERROR:", repr(error))
        traceback.print_exc()
        return jsonify({"error": str(error)}), 500
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=False)
