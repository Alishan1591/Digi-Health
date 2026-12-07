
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

# Load test dataset
test_df = pd.read_csv(PROCESSED_DIR / "diabetes_test.csv")

X_test = test_df.drop(columns=["Outcome"])
y_test = test_df["Outcome"]

# Load training dataset for LIME reference
train_df = pd.read_csv(PROCESSED_DIR / "diabetes_train.csv")
X_train = train_df.drop(columns=["Outcome"])

# Load trained Random Forest model
model_path = MODEL_DIR / "random_forest.joblib"
model = joblib.load(model_path)

print("Diabetes Random Forest model loaded successfully!")
print("Test dataset shape:", X_test.shape)

# Feature names
feature_names = X_test.columns.tolist()

# ---------------- SHAP ----------------

print("\nGenerating SHAP explanations...")

explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_test)

# Handle SHAP output formats
if isinstance(shap_values, list):
    positive_shap = shap_values[1]
elif len(shap_values.shape) == 3:
    positive_shap = shap_values[:, :, 1]
else:
    positive_shap = shap_values

# Global feature importance
mean_importance = np.abs(positive_shap).mean(axis=0)

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Mean_SHAP_Importance": mean_importance
})

importance_df = importance_df.sort_values(
    by="Mean_SHAP_Importance",
    ascending=False
)

importance_df.to_csv(
    OUTPUT_DIR / "diabetes_shap_feature_importance.csv",
    index=False
)

print("\nTop SHAP Features:")
print(importance_df.head(10).to_string(index=False))

# ---------------- LIME ----------------

print("\nGenerating LIME explanation...")

lime_explainer = LimeTabularExplainer(
    training_data=X_train.to_numpy(),
    feature_names=feature_names,
    class_names=["No Diabetes", "Diabetes"],
    mode="classification",
    discretize_continuous=True,
    random_state=42
)

# Explain first test record
sample_index = 0
sample = X_test.iloc[sample_index].to_numpy()

lime_explanation = lime_explainer.explain_instance(
    data_row=sample,
    predict_fn=model.predict_proba,
    num_features=len(feature_names)
)

# Save LIME explanation
lime_df = pd.DataFrame(
    lime_explanation.as_list(),
    columns=["Feature_Condition", "Contribution"]
)

lime_df.to_csv(
    OUTPUT_DIR / "diabetes_lime_explanation.csv",
    index=False
)

# Prediction details
prediction = model.predict(sample.reshape(1, -1))[0]
probabilities = model.predict_proba(sample.reshape(1, -1))[0]

print("\n========== DIABETES PREDICTION ==========")
print("Predicted class:", int(prediction))
print("No Diabetes probability:", round(probabilities[0] * 100, 2), "%")
print("Diabetes probability:", round(probabilities[1] * 100, 2), "%")

print("\n========== LIME EXPLANATION ==========")
print(lime_df.to_string(index=False))

print("\nSHAP and LIME explanations saved successfully!")
print("Output folder:", OUTPUT_DIR)
