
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

RAW_FILE = BASE_DIR / "datasets" / "raw" / "Indian Liver Patient Dataset (ILPD).csv"
PROCESSED_DIR = BASE_DIR / "datasets" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Dataset columns (original file has no header)
columns = [
    "Age",
    "Gender",
    "Total_Bilirubin",
    "Direct_Bilirubin",
    "Alkaline_Phosphotase",
    "Alamine_Aminotransferase",
    "Aspartate_Aminotransferase",
    "Total_Proteins",
    "Albumin",
    "Albumin_and_Globulin_Ratio",
    "Dataset"
]

# Load dataset
df = pd.read_csv(
    RAW_FILE,
    header=None,
    names=columns,
    na_values=["?", "NA", ""]
)

print("Original Dataset Shape:", df.shape)

# Clean categorical values
df["Gender"] = (
    df["Gender"]
    .astype(str)
    .str.strip()
    .replace({"nan": np.nan, "": np.nan})
)

# Numerical features
numeric_features = [
    "Age",
    "Total_Bilirubin",
    "Direct_Bilirubin",
    "Alkaline_Phosphotase",
    "Alamine_Aminotransferase",
    "Aspartate_Aminotransferase",
    "Total_Proteins",
    "Albumin",
    "Albumin_and_Globulin_Ratio"
]

categorical_features = ["Gender"]

# Convert numerical columns
for column in numeric_features:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# Clean target
df["Dataset"] = pd.to_numeric(
    df["Dataset"],
    errors="coerce"
)

df = df.dropna(subset=["Dataset"]).copy()

# Binary target:
# 1 = Liver Disease
# 0 = No Liver Disease
df["Dataset"] = df["Dataset"].map({
    1: 1,
    2: 0
})

df = df.dropna(subset=["Dataset"]).copy()
df["Dataset"] = df["Dataset"].astype(int)

# Separate features and target
X = df[numeric_features + categorical_features]
y = df["Dataset"]

# Stratified train-test split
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

# Fit on training data only
X_train_processed = preprocessor.fit_transform(X_train)
X_test_processed = preprocessor.transform(X_test)

# Transformed feature names
feature_names = preprocessor.get_feature_names_out()

# Create DataFrames
train_df = pd.DataFrame(
    X_train_processed,
    columns=feature_names
)

test_df = pd.DataFrame(
    X_test_processed,
    columns=feature_names
)

train_df["Dataset"] = y_train.reset_index(drop=True)
test_df["Dataset"] = y_test.reset_index(drop=True)

# Save processed datasets
train_df.to_csv(
    PROCESSED_DIR / "liver_train.csv",
    index=False
)

test_df.to_csv(
    PROCESSED_DIR / "liver_test.csv",
    index=False
)

# Save fitted preprocessor
joblib.dump(
    preprocessor,
    PROCESSED_DIR / "liver_preprocessor.joblib"
)

# Summary
print("\n========== LIVER PREPROCESSING SUMMARY ==========")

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
print("liver_train.csv")
print("liver_test.csv")
print("liver_preprocessor.joblib")

print("\nLiver Disease preprocessing completed successfully!")
