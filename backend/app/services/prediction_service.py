
from pathlib import Path
from functools import lru_cache
import warnings

import joblib
import numpy as np
import pandas as pd
import shap

from lime.lime_tabular import LimeTabularExplainer


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[3]

MODEL_DIR = BASE_DIR / "backend" / "models" / "trained"
PROCESSED_DIR = BASE_DIR / "datasets" / "processed"
RAW_DIR = BASE_DIR / "datasets" / "raw"


# ============================================================
# DISEASE CONFIGURATION
# ============================================================

DISEASE_CONFIG = {
    "diabetes": {
        "model_file": "random_forest.joblib",
        "preprocessor_file": "diabetes_preprocessor.joblib",
        "training_file": "diabetes_train.csv",
        "model_name": "Random Forest",
        "labels": {
            0: "No Diabetes",
            1: "Diabetes"
        },
        "target": "Outcome"
    },

    "heart": {
        "model_file": "heart_random_forest.joblib",
        "preprocessor_file": "heart_preprocessor.joblib",
        "training_file": "heart_train.csv",
        "model_name": "Random Forest",
        "labels": {
            0: "No Heart Disease",
            1: "Heart Disease"
        },
        "target": "target"
    },

    "kidney": {
        "model_file": "kidney_random_forest_final.joblib",
        "preprocessor_file": "kidney_preprocessor.joblib",
        "training_file": "kidney_train.csv",
        "model_name": "Random Forest",
        "labels": {
            0: "Not CKD",
            1: "CKD"
        },
        "target": "classification"
    },

    "liver": {
        "model_file": "liver_svm.joblib",
        "preprocessor_file": "liver_preprocessor.joblib",
        "training_file": "liver_train.csv",
        "model_name": "SVM",
        "labels": {
            0: "No Liver Disease",
            1: "Liver Disease"
        },
        "target": "Dataset"
    }
}



# ============================================================
# CLINICAL REFERENCE METADATA
# ============================================================

REFERENCE_RANGES = {
    "glucose": {
        "unit": "mg/dL",
        "range": "70–99 mg/dL (fasting)",
        "note": "Fasting reference only. Confirm the test type before comparing."
    },
    "bloodpressure": {
        "unit": "mmHg",
        "range": "Below 80 mmHg",
        "note": "Adult diastolic blood pressure reference; context matters."
    },
    "bmi": {
        "unit": "kg/m²",
        "range": "18.5–24.9",
        "note": "General adult BMI category; not a laboratory reference."
    },
    "trestbps": {
        "unit": "mmHg",
        "range": "Below 120 mmHg",
        "note": "Adult systolic blood pressure category."
    },
    "sc": {
        "unit": "mg/dL",
        "range": "0.6–1.3",
        "note": "General adult reference; age, sex and laboratory may affect it."
    },
    "creatinine": {
        "unit": "mg/dL",
        "range": "0.6–1.3",
        "note": "General adult reference; age, sex and laboratory may affect it."
    },
    "sod": {
        "unit": "mEq/L",
        "range": "135–145",
        "note": "Typical adult serum sodium reference."
    },
    "pot": {
        "unit": "mEq/L",
        "range": "3.7–5.2",
        "note": "Typical adult serum potassium reference."
    },
    "totalbilirubin": {
        "unit": "mg/dL",
        "range": "0.1–1.2",
        "note": "Typical adult reference."
    },
    "directbilirubin": {
        "unit": "mg/dL",
        "range": "0.0–0.3",
        "note": "Typical adult reference."
    },
    "alkalinephosphotase": {
        "unit": "U/L",
        "range": "40–129",
        "note": "Typical adult male reference; age and sex can affect it."
    },
    "alamineaminotransferase": {
        "unit": "U/L",
        "range": "Male: 7–55; Female: 7–45",
        "note": "Typical adult reference; laboratory ranges vary."
    },
    "aspartateaminotransferase": {
        "unit": "U/L",
        "range": "Male: 8–48; Female: 8–43",
        "note": "Typical adult reference; laboratory ranges vary."
    },
    "albumin": {
        "unit": "g/dL",
        "range": "3.5–5.0",
        "note": "Typical adult reference."
    },
    "totalproteins": {
        "unit": "g/dL",
        "range": "6.3–7.9",
        "note": "Typical adult reference."
    },
}


def normalize_feature_name(name: str) -> str:
    return "".join(
        character.lower()
        for character in str(name)
        if character.isalnum()
    )


def get_feature_reference(feature: str) -> dict:
    normalized = normalize_feature_name(feature)

    metadata = REFERENCE_RANGES.get(normalized)

    if metadata:
        return {
            "unit": metadata["unit"],
            "reference_range": metadata["range"],
            "reference_note": metadata["note"],
            "has_reference_range": True
        }

    return {
        "unit": "",
        "reference_range": "Not established",
        "reference_note": (
            "No universal clinical reference range is assigned "
            "to this model feature."
        ),
        "has_reference_range": False
    }


# ============================================================
# RAW DATASET LOADER
# ============================================================

def load_raw_dataset(disease: str) -> pd.DataFrame:
    """
    Load original datasets.

    Kidney CSV contains original column names.
    Liver ILPD CSV has NO HEADER, so names are assigned manually.
    """

    if disease == "kidney":
        path = RAW_DIR / "kidney.csv"

        if not path.exists():
            raise FileNotFoundError(
                f"Kidney raw dataset not found: {path}"
            )

        df = pd.read_csv(path)

        # Clean categorical values.
        for column in df.select_dtypes(include=["object"]).columns:
            df[column] = df[column].apply(
                lambda value: (
                    value.strip().replace("\t", "")
                    if isinstance(value, str)
                    else value
                )
            )

            df[column] = df[column].replace(
                ["?", "", "nan", "None"],
                np.nan
            )

        return df

    elif disease == "liver":
        path = RAW_DIR / "Indian Liver Patient Dataset (ILPD).csv"

        if not path.exists():
            raise FileNotFoundError(
                f"Liver raw dataset not found: {path}"
            )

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

        # IMPORTANT: header=None because ILPD has no header.
        df = pd.read_csv(
            path,
            header=None,
            names=columns
        )

        for column in df.select_dtypes(include=["object"]).columns:
            df[column] = df[column].apply(
                lambda value: value.strip()
                if isinstance(value, str)
                else value
            )

        return df

    raise ValueError(
        f"No raw dataset loader configured for {disease}"
    )


# ============================================================
# BACKGROUND DATA LOADER
# ============================================================

def load_background_data(
    disease: str,
    preprocessor
):
    """
    Load original, unprocessed feature data and transform it
    using the already-fitted preprocessor.

    This is important for SHAP and LIME.
    """

    if disease in ("kidney", "liver"):
        df = load_raw_dataset(disease)

    else:
        config = DISEASE_CONFIG[disease]
        path = PROCESSED_DIR / config["training_file"]

        if not path.exists():
            raise FileNotFoundError(
                f"Training CSV not found: {path}"
            )

        df = pd.read_csv(path)

    expected_features = list(
        preprocessor.feature_names_in_
    )

    missing = [
        feature for feature in expected_features
        if feature not in df.columns
    ]

    if missing:
        raise ValueError(
            f"{disease} dataset is missing original features: {missing}"
        )

    raw_features = df[expected_features].copy()

    # Transform using the fitted preprocessor.
    transformed = preprocessor.transform(raw_features)

    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()

    transformed = np.asarray(transformed, dtype=float)

    feature_names = list(
        preprocessor.get_feature_names_out()
    )

    if transformed.shape[1] != len(feature_names):
        raise ValueError(
            f"{disease}: transformed feature count does not match "
            f"preprocessor feature names."
        )

    # Limit background rows to keep SHAP/LIME practical.
    background = transformed[:30]

    if len(background) == 0:
        raise ValueError(
            f"No background records available for {disease}"
        )

    return background, feature_names


# ============================================================
# LOAD MODEL AND PREPROCESSOR
# ============================================================

@lru_cache(maxsize=4)
def load_disease_artifacts(disease: str):
    disease = disease.lower().strip()

    if disease not in DISEASE_CONFIG:
        raise ValueError(
            f"Unsupported disease: {disease}. "
            f"Available diseases: {list(DISEASE_CONFIG.keys())}"
        )

    config = DISEASE_CONFIG[disease]

    model_path = MODEL_DIR / config["model_file"]
    preprocessor_path = PROCESSED_DIR / config["preprocessor_file"]

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model file not found: {model_path}"
        )

    if not preprocessor_path.exists():
        raise FileNotFoundError(
            f"Preprocessor file not found: {preprocessor_path}"
        )

    model = joblib.load(model_path)
    preprocessor = joblib.load(preprocessor_path)

    background, transformed_names = load_background_data(
        disease,
        preprocessor
    )

    return {
        "model": model,
        "preprocessor": preprocessor,
        "background": background,
        "transformed_features": transformed_names,
        "input_features": list(preprocessor.feature_names_in_),
        "model_name": config["model_name"],
        "labels": config["labels"]
    }


# ============================================================
# DISEASE INPUT SCHEMA
# ============================================================


def get_disease_schema(disease: str):
    disease = disease.lower().strip()

    artifacts = load_disease_artifacts(disease)

    features = []

    for feature in artifacts["input_features"]:
        features.append({
            "name": feature,
            **get_feature_reference(feature)
        })

    return {
        "disease": disease,
        "model_name": artifacts["model_name"],
        "features": features,
        "labels": {
            str(key): value
            for key, value in artifacts["labels"].items()
        }
    }


# ============================================================
# VALIDATE AND PREPARE USER INPUT
# ============================================================

def prepare_input(
    disease: str,
    features: dict
):
    disease = disease.lower().strip()

    artifacts = load_disease_artifacts(disease)

    expected_features = artifacts["input_features"]

    if not isinstance(features, dict):
        raise ValueError(
            "Features must be supplied as a JSON object."
        )

    missing = [
        feature for feature in expected_features
        if feature not in features
    ]

    extra = [
        feature for feature in features
        if feature not in expected_features
    ]

    if missing:
        raise ValueError(
            f"Missing required features: {missing}"
        )

    if extra:
        raise ValueError(
            f"Unexpected features supplied: {extra}"
        )

    input_df = pd.DataFrame(
        [[features[name] for name in expected_features]],
        columns=expected_features
    )

    transformed = artifacts["preprocessor"].transform(
        input_df
    )

    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()

    transformed = np.asarray(
        transformed,
        dtype=float
    )

    return transformed


# ============================================================
# MODEL PREDICTION
# ============================================================

def get_model_prediction(
    model,
    transformed_input
):
    prediction = int(
        model.predict(transformed_input)[0]
    )

    probability = None

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(
            transformed_input
        )[0]

        classes = list(model.classes_)

        if 1 in classes:
            positive_index = classes.index(1)
            probability = float(
                probabilities[positive_index]
            )

    return prediction, probability


# ============================================================
# SHAP EXPLANATION
# ============================================================

def generate_shap_explanation(
    model,
    background,
    transformed_input,
    feature_names
):
    """
    Generate SHAP explanations for tree models and SVM.

    Random Forest uses TreeExplainer.
    SVM uses KernelExplainer.
    """

    try:
        if hasattr(model, "estimators_"):
            explainer = shap.TreeExplainer(model)

            shap_values = explainer.shap_values(
                transformed_input
            )

        else:
            # KernelExplainer works with SVM decision scores
            # even when probability estimates are unavailable.
            if hasattr(model, "predict_proba"):
                prediction_function = model.predict_proba
            else:
                prediction_function = model.decision_function

            explainer = shap.KernelExplainer(
                prediction_function,
                background
            )

            shap_values = explainer.shap_values(
                transformed_input,
                nsamples=100
            )

        # Handle different SHAP output formats.
        if isinstance(shap_values, list):
            values = np.asarray(shap_values[-1])
        else:
            values = np.asarray(shap_values)

            if values.ndim == 3:
                # Binary/multiclass output:
                # select the positive class when present.
                if values.shape[-1] > 1:
                    values = values[:, :, 1]
                else:
                    values = values[:, :, 0]

        values = np.asarray(values).reshape(-1)

        if len(values) != len(feature_names):
            raise ValueError(
                "SHAP values and transformed feature names "
                "have different lengths."
            )

        explanation = []

        for feature, value in zip(feature_names, values):
            explanation.append({
                "feature": str(feature),
                "shap_value": float(value),
                "importance": float(abs(value))
            })

        explanation.sort(
            key=lambda item: item["importance"],
            reverse=True
        )

        return explanation

    except Exception as error:
        warnings.warn(
            f"SHAP explanation failed: {error}"
        )
        return []


# ============================================================
# LIME EXPLANATION
# ============================================================

def generate_lime_explanation(
    model,
    background,
    transformed_input,
    feature_names
):
    """
    Generate LIME explanations using transformed numeric data.
    """

    try:
        if hasattr(model, "predict_proba"):
            mode = "classification"
            prediction_function = model.predict_proba

        else:
            mode = "regression"
            prediction_function = model.decision_function

        explainer = LimeTabularExplainer(
            training_data=background,
            feature_names=feature_names,
            mode=mode,
            discretize_continuous=True
        )

        row = transformed_input[0]

        explanation = explainer.explain_instance(
            data_row=row,
            predict_fn=prediction_function,
            num_features=min(10, len(feature_names))
        )

        result = []

        for feature, weight in explanation.as_list():
            result.append({
                "feature": str(feature),
                "weight": float(weight)
            })

        return result

    except Exception as error:
        warnings.warn(
            f"LIME explanation failed: {error}"
        )
        return []


# ============================================================
# MAIN PREDICTION FUNCTION
# ============================================================

def predict_disease(
    disease: str,
    features: dict
):
    """
    Main function called by the prediction API route.

    Returns prediction, label, probability, SHAP and LIME.
    """

    disease = disease.lower().strip()

    artifacts = load_disease_artifacts(disease)

    transformed_input = prepare_input(
        disease,
        features
    )

    prediction_code, risk_probability = get_model_prediction(
        artifacts["model"],
        transformed_input
    )

    prediction_label = artifacts["labels"].get(
        prediction_code,
        "Unknown"
    )

    shap_explanation = generate_shap_explanation(
        model=artifacts["model"],
        background=artifacts["background"],
        transformed_input=transformed_input,
        feature_names=artifacts["transformed_features"]
    )

    lime_explanation = generate_lime_explanation(
        model=artifacts["model"],
        background=artifacts["background"],
        transformed_input=transformed_input,
        feature_names=artifacts["transformed_features"]
    )

    return {
        "disease": disease,
        "model_name": artifacts["model_name"],
        "prediction": prediction_code,
        "prediction_code": prediction_code,
        "prediction_label": prediction_label,
        "risk_probability": (
            round(risk_probability, 4)
            if risk_probability is not None
            else None
        ),
        "input_data": features,
        "shap_explanation": shap_explanation,
        "lime_explanation": lime_explanation
     }


# ============================================================
# COMPATIBILITY ALIASES
# ============================================================

def run_prediction(disease: str, features: dict):
    return predict_disease(disease, features)


def get_prediction(disease: str, features: dict):
    

  return {
    "disease": disease,
    "model_name": artifacts["model_name"],
    "prediction": prediction_code,
    "prediction_code": prediction_code,
    "prediction_label": prediction_label,
    "risk_probability": (
        round(risk_probability, 4)
        if risk_probability is not None
        else None
    ),
    "input_data": features,
    "shap_explanation": shap_explanation,
    "lime_explanation": lime_explanation
    }