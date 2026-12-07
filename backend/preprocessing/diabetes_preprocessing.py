
import pandas as pd
import numpy as np
from pathlib import Path
import joblib

from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.metrics import classification_report

# -------------------------------------------------
# 1. PATH CONFIGURATION
# -------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

RAW_FILE = BASE_DIR / "datasets" / "raw" / "diabetes_pima_original.csv"
PROCESSED_DIR = BASE_DIR / "datasets" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------
# 2. LOAD ORIGINAL DATASET
# -------------------------------------------------

columns = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
    "Outcome"
]

df = pd.read_csv(RAW_FILE)

df.columns = df.columns.str.strip()

print("Original Dataset Shape:", df.shape)
print("Dataset Columns:", df.columns.tolist())



# -------------------------------------------------
# 3. BASIC DATA CLEANING
# -------------------------------------------------

df = df.drop_duplicates().copy()

# Convert impossible zero measurements to missing.
# Zero pregnancies is valid, so do not modify it.

invalid_zero_columns = [
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI"
]

for column in invalid_zero_columns:
    df[column] = df[column].replace(0, np.nan)

# -------------------------------------------------
# 4. SEPARATE FEATURES AND TARGET
# -------------------------------------------------

X = df.drop(columns=["Outcome"])
y = df["Outcome"]

# -------------------------------------------------
# 5. TRAIN-TEST SPLIT
# -------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# -------------------------------------------------
# 6. IMPUTATION AND SCALING
# -------------------------------------------------

numeric_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", numeric_pipeline, X.columns.tolist())
    ]
)

X_train_processed = preprocessor.fit_transform(X_train)
X_test_processed = preprocessor.transform(X_test)
joblib.dump(
    preprocessor,
    PROCESSED_DIR / "diabetes_preprocessor.joblib"
)

print("Preprocessor saved successfully!")

# -------------------------------------------------
# 7. SAVE PROCESSED DATASETS
# -------------------------------------------------

feature_columns = X.columns.tolist()

train_df = pd.DataFrame(
    X_train_processed,
    columns=feature_columns
)

train_df["Outcome"] = y_train.reset_index(drop=True)

test_df = pd.DataFrame(
    X_test_processed,
    columns=feature_columns
)

test_df["Outcome"] = y_test.reset_index(drop=True)

train_df.to_csv(
    PROCESSED_DIR / "diabetes_train.csv",
    index=False
)

test_df.to_csv(
    PROCESSED_DIR / "diabetes_test.csv",
    index=False
)

# -------------------------------------------------
# 8. SUMMARY
# -------------------------------------------------

print("\n========== DIABETES PREPROCESSING SUMMARY ==========")

print("Cleaned Dataset Shape:", df.shape)
print("Training Records:", len(X_train_processed))
print("Testing Records:", len(X_test_processed))

print("\nTraining Target Distribution:")
print(y_train.value_counts())

print("\nTesting Target Distribution:")
print(y_test.value_counts())

print("\nMissing Values After Imputation:")
print(train_df.isnull().sum().sum())

print("\nSaved Files:")
print("diabetes_train.csv")
print("diabetes_test.csv")

print("\nDiabetes preprocessing completed successfully!")
