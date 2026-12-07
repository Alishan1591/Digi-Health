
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
train_df = pd.read_csv(PROCESSED_DIR / "liver_train.csv")
test_df = pd.read_csv(PROCESSED_DIR / "liver_test.csv")

X_train = train_df.drop(columns=["Dataset"])
X_test = test_df.drop(columns=["Dataset"])

# Load trained SVM model
model_path = MODEL_DIR / "liver_svm.joblib"
model = joblib.load(model_path)

print("Liver Disease SVM loaded successfully!")
print("Training shape:", X_train.shape)
print("Test shape:", X_test.shape)
print("Model classes:", model.classes_)

feature_names = X_test.columns.tolist()

# Prediction function
def predict_probability(data):
    data_df = pd.DataFrame(data, columns=feature_names)
    return model.predict_proba(data_df)

# ---------------- SHAP ----------------

print("\nGenerating SHAP explanations using KernelExplainer...")

# Small background sample to reduce computation time
background = shap.sample(
    X_train,
    min(30, len(X_train)),
    random_state=42
)

shap_explainer = shap.KernelExplainer(
    predict_probability,
    background
)

# Explain a small test sample
explain_samples = X_test.iloc[:10]

shap_values = shap_explainer.shap_values(
    explain_samples,
    nsamples=100
)

# Extract positive class SHAP values
if isinstance(shap_values, list):
    positive_shap = shap_values[1]
elif isinstance(shap_values, shap.Explanation):
    positive_shap = shap_values.values
    if positive_shap.ndim == 3:
        positive_shap = positive_shap[:, :, 1]
elif len(np.asarray(shap_values).shape) == 3:
    positive_shap = np.asarray(shap_values)[:, :, 1]
else:
    positive_shap = np.asarray(shap_values)

mean_importance = np.abs(positive_shap).mean(axis=0)

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Mean_SHAP_Importance": mean_importance
}).sort_values(
    by="Mean_SHAP_Importance",
    ascending=False
)

importance_df.to_csv(
    OUTPUT_DIR / "liver_shap_feature_importance.csv",
    index=False
)

print("\nTop SHAP Features:")
print(importance_df.head(10).to_string(index=False))

# ---------------- LIME ----------------

print("\nGenerating LIME explanation...")

class_names = [f"Class {c}" for c in model.classes_]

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
    OUTPUT_DIR / "liver_lime_explanation.csv",
    index=False
)

# ---------------- PREDICTION ----------------

sample_df = X_test.iloc[[sample_index]]
prediction = model.predict(sample_df)[0]
probabilities = model.predict_proba(sample_df)[0]

print("\n========== LIVER DISEASE PREDICTION ==========")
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
