
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]

RAW_FILE = BASE_DIR / "datasets" / "raw" / "kidney.csv"
PROCESSED_DIR = BASE_DIR / "datasets" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(RAW_FILE)

print("Original Dataset Shape:", df.shape)

# Clean column names
df.columns = df.columns.str.strip()

# Numerical features
numeric_features = [
    "age", "bp", "sg", "al", "su", "bgr", "bu",
    "sc", "sod", "pot", "hemo", "pcv", "wbcc", "rbcc"
]

# Categorical features
categorical_features = [
    "rbc", "pc", "pcc", "ba", "htn",
    "dm", "cad", "appet", "pe", "ane"
]

# Clean categorical values and whitespace
for column in categorical_features:
    df[column] = (
        df[column]
        .astype(str)
        .str.strip()
        .replace({
            "": np.nan,
            "nan": np.nan,
            "None": np.nan,
            "<NA>": np.nan
        })
    )

# Convert numerical columns to numeric
for column in numeric_features:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# Clean target labels
df["classification"] = (
    df["classification"]
    .astype("string")
    .str.strip()
    .str.lower()
)

# Remove records with missing target
df = df.dropna(subset=["classification"]).copy()

# Binary target encoding
df["classification"] = df["classification"].map({
    "ckd": 1,
    "notckd": 0
})

# Remove any invalid target records
df = df.dropna(subset=["classification"]).copy()
df["classification"] = df["classification"].astype(int)

# Separate features and target
X = df[numeric_features + categorical_features]
y = df["classification"]

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Numerical preprocessing
numeric_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

# Categorical preprocessing
categorical_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=False
    ))
])

# Combined preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features)
    ]
)

# Fit only on training data
X_train_processed = preprocessor.fit_transform(X_train)
X_test_processed = preprocessor.transform(X_test)

# Get transformed feature names
feature_names = preprocessor.get_feature_names_out()

# Create processed DataFrames
train_df = pd.DataFrame(
    X_train_processed,
    columns=feature_names
)

test_df = pd.DataFrame(
    X_test_processed,
    columns=feature_names
)

train_df["classification"] = y_train.reset_index(drop=True)
test_df["classification"] = y_test.reset_index(drop=True)

# Save processed datasets
train_df.to_csv(
    PROCESSED_DIR / "kidney_train.csv",
    index=False
)

test_df.to_csv(
    PROCESSED_DIR / "kidney_test.csv",
    index=False
)

# Save fitted preprocessor
joblib.dump(
    preprocessor,
    PROCESSED_DIR / "kidney_preprocessor.joblib"
)

# Summary
print("\n========== KIDNEY PREPROCESSING SUMMARY ==========")

print("Cleaned Dataset Shape:", df.shape)
print("Training Records:", len(X_train))
print("Testing Records:", len(X_test))

print("\nTraining Target Distribution:")
print(y_train.value_counts().sort_index())

print("\nTesting Target Distribution:")
print(y_test.value_counts().sort_index())

print("\nMissing Values Before Imputation:")
print(X.isnull().sum())

print("\nMissing Values After Imputation:")
print(
    np.isnan(X_train_processed).sum()
    + np.isnan(X_test_processed).sum()
)

print("\nTransformed Feature Count:", len(feature_names))

print("\nSaved Files:")
print("kidney_train.csv")
print("kidney_test.csv")
print("kidney_preprocessor.joblib")

print("\nKidney Disease preprocessing completed successfully!")
