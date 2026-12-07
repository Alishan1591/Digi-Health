
import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

BASE_DIR = Path(__file__).resolve().parents[2]

TRAIN_FILE = BASE_DIR / "datasets/processed/kidney_train.csv"
TEST_FILE = BASE_DIR / "datasets/processed/kidney_test.csv"

MODEL_DIR = BASE_DIR / "backend/models/trained"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Load original train and untouched test data
train_df = pd.read_csv(TRAIN_FILE)
test_df = pd.read_csv(TEST_FILE)

TARGET = "classification"

X_train = train_df.drop(columns=[TARGET])
y_train = train_df[TARGET].astype(int)

X_test = test_df.drop(columns=[TARGET])
y_test = test_df[TARGET].astype(int)

# Train Random Forest
model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=42
)

print("Training final Kidney Random Forest...")
model.fit(X_train, y_train)

# Evaluate once on untouched test set
predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)[:, 1]

metrics = {
    "Model": "Random Forest",
    "Accuracy": accuracy_score(y_test, predictions),
    "Precision": precision_score(y_test, predictions),
    "Recall": recall_score(y_test, predictions),
    "F1 Score": f1_score(y_test, predictions),
    "ROC-AUC": roc_auc_score(y_test, probabilities)
}

print("\n========== FINAL KIDNEY TEST RESULTS ==========")

for key, value in metrics.items():
    if isinstance(value, float):
        print(f"{key}: {value:.4f}")
    else:
        print(f"{key}: {value}")

print("\n========== CLASSIFICATION REPORT ==========")
print(classification_report(
    y_test,
    predictions,
    target_names=["Not CKD", "CKD"]
))

# Save final model
model_path = MODEL_DIR / "kidney_random_forest_final.joblib"
joblib.dump(model, model_path)

# Save confusion matrix
cm = confusion_matrix(y_test, predictions)

cm_df = pd.DataFrame(
    cm,
    index=["Actual Not CKD", "Actual CKD"],
    columns=["Predicted Not CKD", "Predicted CKD"]
)

cm_path = MODEL_DIR / "kidney_final_confusion_matrix.csv"
cm_df.to_csv(cm_path)

# Save metrics
metrics_path = MODEL_DIR / "kidney_final_metrics.csv"
pd.DataFrame([metrics]).to_csv(metrics_path, index=False)

print("\nSaved final model:", model_path)
print("Saved confusion matrix:", cm_path)
print("Saved metrics:", metrics_path)

print("\nFinal Kidney evaluation completed!")
