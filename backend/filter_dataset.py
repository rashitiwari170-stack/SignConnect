
import pandas as pd

# Load dataset metadata
df = pd.read_csv("dataset/metadata.csv")

# Show available columns
print("Columns:", df.columns.tolist())

# Show gesture counts
print("\nGesture counts:")
print(df["word"].value_counts())

# Show dataset sources
print("\nSources:")
print(df["dataset"].value_counts())

# Check our required gestures source-wise
target_words = [
    "hello",
    "sorry",
    "thank you",
    "goodbye",
    "okay",
    "help"
]

target_df = df[
    df["word"].str.lower().isin(target_words)
]

print("\nRequired gestures by source:")
print(
    target_df.groupby(["word", "dataset", "license"])
    .size()
)

