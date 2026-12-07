import joblib
from pathlib import Path

from final_model_selection import FINAL_MODEL_SELECTION

BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_DIR = BASE_DIR / "backend" / "models" / "trained"

print("\n========== FINAL MODEL VERIFICATION ==========\n")

loaded_models = {}

for disease, config in FINAL_MODEL_SELECTION.items():

    model_path = MODEL_DIR / config["model_file"]

    print(f"Disease: {disease}")
    print(f"Model: {config['model_name']}")
    print(f"File: {config['model_file']}")

    if not model_path.exists():
        print("STATUS: FILE NOT FOUND\n")
        continue

    model = joblib.load(model_path)
    loaded_models[disease] = model

    print("STATUS: LOADED SUCCESSFULLY")
    print(f"Classes: {model.classes_}")
    print("-" * 45)

print("\nTotal models loaded:", len(loaded_models))
print("Verification completed.")