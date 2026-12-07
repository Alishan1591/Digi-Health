
import pandas as pd
from pathlib import Path

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier

BASE_DIR = Path(__file__).resolve().parents[2]

TRAIN_FILE = BASE_DIR / "datasets" / "processed" / "kidney_train.csv"
OUTPUT_FILE = BASE_DIR / "backend" / "models" / "trained" / "kidney_cross_validation.csv"

df = pd.read_csv(TRAIN_FILE)

X = df.drop(columns=["classification"])
y = df["classification"].astype(int)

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

print("Kidney Cross-Validation")
print("Training records:", len(X))
print("Positive class 1 = CKD")
print("Negative class 0 = Not CKD")

for name, model in models.items():

    print(f"\nValidating {name}...")

    scores = cross_validate(
        model,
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

print("\n========== FINAL 5-FOLD RESULTS ==========")
print(results_df.to_string(index=False))

print("\nSaved:", OUTPUT_FILE)
