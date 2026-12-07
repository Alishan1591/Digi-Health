
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_DIR = BASE_DIR / "backend" / "models" / "trained"

diseases = {
    "Diabetes": "diabetes_model_comparison.csv",
    "Heart Disease": "heart_model_comparison.csv",
    "Kidney Disease": "kidney_model_comparison.csv",
    "Liver Disease": "liver_model_comparison.csv"
}

all_results = []

# Read and combine all disease reports
for disease, filename in diseases.items():

    file_path = MODEL_DIR / filename

    if not file_path.exists():
        print(f"Missing report: {filename}")
        continue

    df = pd.read_csv(file_path)
    df.insert(0, "Disease", disease)

    all_results.append(df)

# Combine results
if not all_results:
    raise FileNotFoundError("No comparison reports found!")

master_df = pd.concat(all_results, ignore_index=True)

# Sort results by disease and ROC-AUC
master_df = master_df.sort_values(
    by=["Disease", "ROC-AUC"],
    ascending=[True, False]
)

# Save master report
output_file = MODEL_DIR / "master_model_comparison.csv"

master_df.to_csv(output_file, index=False)

print("\n========== MASTER MODEL COMPARISON ==========")
print(master_df.to_string(index=False))

print("\n========== BEST MODEL FOR EACH DISEASE ==========")

best_models = master_df.loc[
    master_df.groupby("Disease")["ROC-AUC"].idxmax()
]

print(
    best_models[
        ["Disease", "Model", "Accuracy", "Recall", "F1 Score", "ROC-AUC"]
    ].to_string(index=False)
)

print("\nTotal models compared:", len(master_df))
print("Master report saved at:", output_file)
