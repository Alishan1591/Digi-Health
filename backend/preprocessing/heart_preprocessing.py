
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]

RAW_FILE = BASE_DIR / "datasets" / "raw" / "heart.csv"
PROCESSED_DIR = BASE_DIR / "datasets" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Cleveland dataset columns
columns = [
    "age", "sex", "cp", "trestbps", "chol", "fbs",
    "restecg", "thalach", "exang", "oldpeak",
    "slope", "ca", "thal", "target"
]

# Load original dataset
df = pd.read_csv(
    RAW_FILE,
    header=None,
    names=columns,
    na_values="?"
)

print("Original Dataset Shape:", df.shape)
print("Dataset Columns:", df.columns.tolist())

# Convert all columns to numeric
for column in columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Remove duplicate records
df = df.drop_duplicates().copy()

# Remove records with missing target
df = df.dropna(subset=["target"]).copy()

# Convert target into binary classification
df["target"] = (df["target"] > 0).astype(int)

# Separate features and target
X = df.drop(columns=["target"])
y = df["target"]

# Stratified train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Numeric preprocessing pipeline
numeric_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", numeric_pipeline, X.columns.tolist())
    ]
)

# Fit only on training data
X_train_processed = preprocessor.fit_transform(X_train)
X_test_processed = preprocessor.transform(X_test)

# Save fitted preprocessor
joblib.dump(
    preprocessor,
    PROCESSED_DIR / "heart_preprocessor.joblib"
)

# Save processed training data
train_df = pd.DataFrame(
    X_train_processed,
    columns=X.columns
)
train_df["target"] = y_train.reset_index(drop=True)

# Save processed testing data
test_df = pd.DataFrame(
    X_test_processed,
    columns=X.columns
)
test_df["target"] = y_test.reset_index(drop=True)

train_df.to_csv(
    PROCESSED_DIR / "heart_train.csv",
    index=False
)

test_df.to_csv(
    PROCESSED_DIR / "heart_test.csv",
    index=False
)

# Summary
print("\n========== HEART PREPROCESSING SUMMARY ==========")

print("Cleaned Dataset Shape:", df.shape)
print("Training Records:", len(X_train))
print("Testing Records:", len(X_test))

print("\nTraining Target Distribution:")
print(y_train.value_counts().sort_index())

print("\nTesting Target Distribution:")
print(y_test.value_counts().sort_index())

print("\nMissing Values in Original Features:")
print(X.isnull().sum())

print("\nMissing Values After Imputation:")
print(pd.DataFrame(X_train_processed, columns=X.columns).isnull().sum().sum())

print("\nSaved Files:")
print("heart_train.csv")
print("heart_test.csv")
print("heart_preprocessor.joblib")

print("\nHeart Disease preprocessing completed successfully!")
