
import pandas as pd
import joblib
from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]

TRAIN_FILE = BASE_DIR / "datasets" / "processed" / "kidney_train.csv"
TEST_FILE = BASE_DIR / "datasets" / "processed" / "kidney_test.csv"

MODEL_DIR = BASE_DIR / "backend" / "models" / "trained"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Load processed datasets
train_df = pd.read_csv(TRAIN_FILE)
test_df = pd.read_csv(TEST_FILE)

TARGET = "classification"

X_train = train_df.drop(columns=[TARGET])
y_train = train_df[TARGET].astype(int)

X_test = test_df.drop(columns=[TARGET])
y_test = test_df[TARGET].astype(int)

print("Kidney training data:", X_train.shape)
print("Kidney testing data:", X_test.shape)
print("\nTraining target distribution:")
print(y_train.value_counts())

# Define five ML models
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

results = []

# Train and evaluate models
for name, model in models.items():

    print(f"\nTraining {name}...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    metrics = {
        "Model": name,
        "Accuracy": accuracy_score(y_test, predictions),
        "Precision": precision_score(
            y_test, predictions, zero_division=0
        ),
        "Recall": recall_score(
            y_test, predictions, zero_division=0
        ),
        "F1 Score": f1_score(
            y_test, predictions, zero_division=0
        ),
        "ROC-AUC": roc_auc_score(y_test, probabilities)
    }

    results.append(metrics)

    # Save model
    filename = name.lower().replace(" ", "_")
    joblib.dump(model, MODEL_DIR / f"kidney_{filename}.joblib")

    # Save confusion matrix
    cm = confusion_matrix(y_test, predictions)

    cm_df = pd.DataFrame(
        cm,
        index=["Actual 0", "Actual 1"],
        columns=["Predicted 0", "Predicted 1"]
    )

    cm_df.to_csv(
        MODEL_DIR / f"kidney_{filename}_confusion_matrix.csv"
    )

    print(classification_report(
        y_test, predictions, zero_division=0
    ))

# Save model comparison
results_df = pd.DataFrame(results)
results_df = results_df.sort_values(
    by="ROC-AUC",
    ascending=False
)

results_df.to_csv(
    MODEL_DIR / "kidney_model_comparison.csv",
    index=False
)

print("\n========== KIDNEY MODEL COMPARISON ==========")
print(results_df.to_string(index=False))

print("\nAll five Kidney Disease models trained successfully!")
print("Saved outputs in:", MODEL_DIR)
