import cv2
import joblib
import pandas as pd

# Load new trained model
model = joblib.load("../model/signconnect_model_new.pkl")
encoder = joblib.load("../model/label_encoder_new.pkl")
print("New model loaded successfully!")
print("Gestures:", list(encoder.classes_))

# Load test data

df = pd.read_csv("../dataset/landmarks/landmarks.csv")
feature_columns = [
    col for col in df.columns
    if col.startswith("f") and col[1:].isdigit()
]

X = df[feature_columns]

print("Feature count:", X.shape[1])
print("Test ready!")