
import os
import pandas as pd
import joblib

from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
from pathlib import Path

# Load extracted landmark data
BASE_DIR = Path(__file__).resolve().parent.parent

data_path = BASE_DIR / "dataset" / "landmarks" / "landmarks.csv"
df = pd.read_csv(data_path)
df = df[df["gesture"] != "goodbye"].copy()

# Separate features and labels


# Separate features and labels
feature_columns = [
    col for col in df.columns
    if col.startswith("f") and col[1:].isdigit()
]

X = df[feature_columns]
y = df["gesture"]

# Keep videos from the same source together
groups = df["gesture"].astype(str) + "/" + df["video"].astype(str)
print(df.groupby("gesture")["video"].nunique())
print("\nVideos per gesture:")
print(df.groupby("gesture")["video"].nunique())

# Encode gesture names
encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y)

# Split training and testing data by video
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

train_idx, test_idx = next(
    splitter.split(X, y_encoded, groups)
)

X_train = X.iloc[train_idx]
X_test = X.iloc[test_idx]

y_train = y_encoded[train_idx]
y_test = y_encoded[test_idx]
print("\nTest data gesture counts:")
print(pd.Series(encoder.inverse_transform(y_test)).value_counts())

# Create and train AI model
model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    class_weight="balanced",
    max_features="sqrt"
)

print("Training SignConnect AI model...")
model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\nModel Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        predictions,
        labels=range(len(encoder.classes_)),
        target_names=encoder.classes_,
        zero_division=0
    )
)

# Save trained model
MODEL_DIR = BASE_DIR / "model"
os.makedirs(MODEL_DIR, exist_ok=True)

joblib.dump(model, MODEL_DIR / "signconnect_model_new.pkl")
joblib.dump(encoder, MODEL_DIR / "label_encoder_new.pkl")

print("\nModel training completed!")
print("Model saved successfully!")
