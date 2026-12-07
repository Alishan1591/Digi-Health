
import pandas as pd
import numpy as np
import shap
import joblib

from pathlib import Path
from lime.lime_tabular import LimeTabularExplainer

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DIR = BASE_DIR / "datasets" / "processed"
MODEL_DIR = BASE_DIR / "backend" / "models" / "trained"
OUTPUT_DIR = BASE_DIR / "backend" / "explainability" / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load datasets
train_df = pd.read_csv(PROCESSED_DIR / "kidney_train.csv")
test_df = pd.read_csv(PROCESSED_DIR / "kidney_test.csv")

# Automatically detect target column
possible_targets = [
    "classification", "target", "Class", "Outcome", "label"
]

target_column = next(
    (col for col in possible_targets if col in train_df.columns),
    None
)

if target_column is None:
    raise ValueError(
        f"Target column not found. Available columns: {train_df.columns.tolist()}"
    )

X_train = train_df.drop(columns=[target_column])
X_test = test_df.drop(columns=[target_column])

# Load Kidney Random Forest model
model_path = MODEL_DIR / "kidney_random_forest_final.joblib"
model = joblib.load(model_path)

print("Kidney Random Forest loaded successfully!")
print("Target column:", target_column)
print("Test dataset shape:", X_test.shape)
print("Model classes:", model.classes_)

feature_names = X_test.columns.tolist()

# Prediction function with feature names
def predict_probability(data):
    data_df = pd.DataFrame(data, columns=feature_names)
    return model.predict_proba(data_df)

# ---------------- SHAP ----------------

print("\nGenerating SHAP explanations...")

explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_test)

if isinstance(shap_values, list):
    positive_shap = shap_values[1]
elif isinstance(shap_values, shap.Explanation):
    positive_shap = shap_values.values
    if positive_shap.ndim == 3:
        positive_shap = positive_shap[:, :, 1]
elif len(shap_values.shape) == 3:
    positive_shap = shap_values[:, :, 1]
else:
    positive_shap = shap_values

mean_importance = np.abs(positive_shap).mean(axis=0)

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Mean_SHAP_Importance": mean_importance
}).sort_values(
    by="Mean_SHAP_Importance",
    ascending=False
)

importance_df.to_csv(
    OUTPUT_DIR / "kidney_shap_feature_importance.csv",
    index=False
)

print("\nTop SHAP Features:")
print(importance_df.head(10).to_string(index=False))

# ---------------- LIME ----------------

print("\nGenerating LIME explanation...")

class_names = ["Not CKD", "CKD"]

lime_explainer = LimeTabularExplainer(
    training_data=X_train.to_numpy(),
    feature_names=feature_names,
    class_names=class_names,
    mode="classification",
    discretize_continuous=True,
    random_state=42
)

sample_index = 0
sample = X_test.iloc[sample_index].to_numpy()

lime_explanation = lime_explainer.explain_instance(
    data_row=sample,
    predict_fn=predict_probability,
    num_features=len(feature_names)
)

lime_df = pd.DataFrame(
    lime_explanation.as_list(),
    columns=["Feature_Condition", "Contribution"]
)

lime_df.to_csv(
    OUTPUT_DIR / "kidney_lime_explanation.csv",
    index=False
)

# ---------------- PREDICTION ----------------

sample_df = X_test.iloc[[sample_index]]
prediction = model.predict(sample_df)[0]
probabilities = model.predict_proba(sample_df)[0]

print("\n========== KIDNEY DISEASE PREDICTION ==========")
print("Predicted class:", prediction)

for class_label, probability in zip(model.classes_, probabilities):
    print(
        f"Class {class_label} probability: "
        f"{probability * 100:.2f}%"
    )

print("\n========== LIME EXPLANATION ==========")
print(lime_df.to_string(index=False))

print("\nSHAP and LIME explanations saved successfully!")
print("Output folder:", OUTPUT_DIR)
