
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

RAW_FILE = BASE_DIR / "datasets" / "raw" / "kidney.csv"
TRAIN_FILE = BASE_DIR / "datasets" / "processed" / "kidney_train.csv"
TEST_FILE = BASE_DIR / "datasets" / "processed" / "kidney_test.csv"

# Load original dataset
raw_df = pd.read_csv(RAW_FILE)

print("========== RAW DATASET AUDIT ==========")
print("Original shape:", raw_df.shape)

# Check duplicate records
print("Exact duplicate rows:", raw_df.duplicated().sum())

# Check duplicate feature patterns
feature_columns = [
    col for col in raw_df.columns
    if col != "classification"
]

print(
    "Duplicate feature rows:",
    raw_df.duplicated(subset=feature_columns).sum()
)

# Load processed train and test datasets
train_df = pd.read_csv(TRAIN_FILE)
test_df = pd.read_csv(TEST_FILE)

X_train = train_df.drop(columns=["classification"])
X_test = test_df.drop(columns=["classification"])

# Check exact feature overlap between train and test
train_keys = set(
    map(tuple, X_train.astype(str).to_numpy())
)

test_keys = set(
    map(tuple, X_test.astype(str).to_numpy())
)

overlap = train_keys.intersection(test_keys)

print("\n========== TRAIN TEST OVERLAP ==========")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Exact feature patterns appearing in both:", len(overlap))

print("\n========== TARGET DISTRIBUTION ==========")
print("Training:")
print(train_df["classification"].value_counts().sort_index())

print("\nTesting:")
print(test_df["classification"].value_counts().sort_index())

print("\nKidney data audit completed.")
