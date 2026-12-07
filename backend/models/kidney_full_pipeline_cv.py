
import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier

BASE_DIR = Path(__file__).resolve().parents[2]

RAW_FILE = BASE_DIR / "datasets" / "raw" / "kidney.csv"
OUTPUT_FILE = (
    BASE_DIR / "backend" / "models" / "trained"
    / "kidney_full_pipeline_cv.csv"
)

numeric_features = [
    "age", "bp", "sg", "al", "su", "bgr", "bu",
    "sc", "sod", "pot", "hemo", "pcv", "wbcc", "rbcc"
]

categorical_features = [
    "rbc", "pc", "pcc", "ba", "htn",
    "dm", "cad", "appet", "pe", "ane"
]

# Load and clean raw data
df = pd.read_csv(RAW_FILE)
df.columns = df.columns.str.strip()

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

for column in numeric_features:
    df[column] = pd.to_numeric(
        df[column], errors="coerce"
    )

df["classification"] = (
    df["classification"]
    .astype("string")
    .str.strip()
    .str.lower()
)

df = df.dropna(subset=["classification"]).copy()

df["classification"] = df["classification"].map({
    "ckd": 1,
    "notckd": 0
})

df = df.dropna(subset=["classification"]).copy()
df["classification"] = df["classification"].astype(int)

X = df[numeric_features + categorical_features]
y = df["classification"]

# Preprocessing: fit independently inside every CV fold
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=False
    ))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_features),
    ("categorical", categorical_pipeline, categorical_features)
])

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=3000,
        class_weight="balanced",
        random_state=42
    ),

    "Decision Tree": DecisionTreeClassifier(
        class_weight="balanced",
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=42
    ),

    "XGBoost": XGBClassifier(
        n_estimators=200,
        max_depth=3,
        learning_rate=0.05,
        eval_metric="logloss",
        random_state=42
    ),

    "SVM": SVC(
        probability=True,
        class_weight="balanced",
        random_state=42
    )
}

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

scoring = {
    "accuracy": "accuracy",
    "precision": "precision",
    "recall": "recall",
    "f1": "f1",
    "roc_auc": "roc_auc"
}

results = []

print("========== FULL PIPELINE KIDNEY CV ==========")
print("Total records:", len(X))
print("Features:", X.shape[1])
print("Class 0 = Not CKD | Class 1 = CKD")

for name, model in models.items():

    print(f"\nValidating {name}...")

    full_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", model)
    ])

    scores = cross_validate(
        full_pipeline,
        X,
        y,
        cv=cv,
        scoring=scoring,
        n_jobs=1,
        error_score="raise"
    )

    results.append({
        "Model": name,
        "Accuracy Mean": scores["test_accuracy"].mean(),
        "Accuracy Std": scores["test_accuracy"].std(),
        "Precision Mean": scores["test_precision"].mean(),
        "Recall Mean": scores["test_recall"].mean(),
        "F1 Mean": scores["test_f1"].mean(),
        "ROC-AUC Mean": scores["test_roc_auc"].mean()
    })

    print("Accuracy:", round(scores["test_accuracy"].mean(), 4))
    print("Recall:", round(scores["test_recall"].mean(), 4))
    print("F1:", round(scores["test_f1"].mean(), 4))
    print("ROC-AUC:", round(scores["test_roc_auc"].mean(), 4))

results_df = pd.DataFrame(results).sort_values(
    by="ROC-AUC Mean",
    ascending=False
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
results_df.to_csv(OUTPUT_FILE, index=False)

print("\n========== FINAL FULL PIPELINE RESULTS ==========")
print(results_df.to_string(index=False))

print("\nSaved:", OUTPUT_FILE)
