
import io
import os
import re
from pathlib import Path

import fitz
import pytesseract
from PIL import Image

from backend.app.services.prediction_service import (
    load_disease_artifacts,
)


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_PDF_PAGES = 15

# If Tesseract is not available through PATH, set its executable here.
# Example:
# pytesseract.pytesseract.tesseract_cmd = (
#     r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# )
TESSERACT_PATH = os.getenv("TESSERACT_CMD")

if TESSERACT_PATH:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


# Common report labels mapped to model feature names.
# The actual feature list is always loaded from the selected model.
FEATURE_ALIASES = {
    "pregnancies": ["pregnancies", "number of pregnancies"],
    "glucose": ["glucose", "blood glucose", "fasting glucose", "blood sugar"],
    "bloodpressure": ["blood pressure", "diastolic blood pressure"],
    "skinthickness": ["skin thickness", "skinfold thickness"],
    "insulin": ["insulin", "serum insulin"],
    "bmi": ["bmi", "body mass index"],
    "diabetespedigreefunction": [
        "diabetes pedigree function",
        "diabetes pedigree",
        "pedigree function",
    ],
    "age": ["age"],

    "sex": ["sex", "gender"],
    "cp": ["chest pain type", "chest pain"],
    "trestbps": [
        "trestbps",
        "resting blood pressure",
        "resting bp",
        "systolic blood pressure",
    ],
    "chol": ["cholesterol", "serum cholesterol", "chol"],
    "fbs": ["fasting blood sugar", "fbs"],
    "restecg": ["resting ecg", "restecg", "ecg"],
    "thalach": ["maximum heart rate", "max heart rate", "thalach"],
    "exang": ["exercise induced angina", "exang"],
    "oldpeak": ["oldpeak", "st depression"],
    "slope": ["slope"],
    "ca": ["number of major vessels", "major vessels", "ca"],
    "thal": ["thal", "thalassemia"],

    "bp": ["blood pressure", "bp"],
    "sg": ["specific gravity", "sg"],
    "al": ["albumin", "al"],
    "su": ["sugar", "urine sugar", "su"],
    "rbc": ["red blood cells", "rbc"],
    "pc": ["pus cell", "pus cells", "pc"],
    "pcc": ["pus cell clumps", "pcc"],
    "ba": ["bacteria", "ba"],
    "bgr": ["blood glucose random", "random blood glucose", "bgr"],
    "bu": ["blood urea", "urea", "bu"],
    "sc": ["serum creatinine", "creatinine", "sc"],
    "sod": ["sodium", "sod"],
    "pot": ["potassium", "pot"],
    "hemo": ["hemoglobin", "haemoglobin", "hemo"],
    "pcv": ["packed cell volume", "pcv"],
    "wc": ["white blood cell count", "wbc", "wc"],
    "rc": ["red blood cell count", "rc"],
    "htn": ["hypertension", "htn"],
    "dm": ["diabetes mellitus", "dm"],
    "cad": ["coronary artery disease", "cad"],
    "appet": ["appetite", "appet"],
    "pe": ["pedal edema", "pe"],
    "ane": ["anemia", "anaemia", "ane"],

    "totalbilirubin": ["total bilirubin", "total_bilirubin"],
    "directbilirubin": ["direct bilirubin", "direct_bilirubin"],
    "alkalinephosphotase": [
        "alkaline phosphatase",
        "alkaline_phosphotase",
        "alp",
    ],
    "alamineaminotransferase": [
        "alamine aminotransferase",
        "alanine aminotransferase",
        "alt",
        "sgpt",
    ],
    "aspartateaminotransferase": [
        "aspartate aminotransferase",
        "ast",
        "sgot",
    ],
    "totalproteins": ["total proteins", "total protein"],
    "albumin": ["albumin"],
    "albuminandglobulinratio": [
        "albumin and globulin ratio",
        "albumin globulin ratio",
        "a/g ratio",
    ],
}


def normalize_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def extract_text_from_image(file_bytes: bytes) -> str:
    try:
        image = Image.open(io.BytesIO(file_bytes)).convert("RGB")
        return pytesseract.image_to_string(image)
    except pytesseract.TesseractNotFoundError as error:
        raise RuntimeError(
            "Tesseract OCR is not installed or its executable path is not configured."
        ) from error
    except Exception as error:
        raise ValueError(f"Could not read image: {error}") from error


def extract_text_from_pdf(file_bytes: bytes) -> str:
    try:
        document = fitz.open(stream=file_bytes, filetype="pdf")

        if document.page_count > MAX_PDF_PAGES:
            raise ValueError(
                f"PDF contains too many pages. Maximum allowed is {MAX_PDF_PAGES}."
            )

        page_text = [
            page.get_text("text")
            for page in document
        ]

        text = "\n".join(page_text).strip()

        # Scanned PDFs often contain no selectable text.
        if len(text) < 20:
            try:
                ocr_parts = []

                for page in document:
                    pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                    image = Image.open(
                        io.BytesIO(pixmap.tobytes("png"))
                    ).convert("RGB")

                    ocr_parts.append(
                        pytesseract.image_to_string(image)
                    )

                text = "\n".join(ocr_parts).strip()

            except pytesseract.TesseractNotFoundError as error:
                raise RuntimeError(
                    "This appears to be a scanned PDF. Install Tesseract OCR "
                    "or configure TESSERACT_CMD to extract its text."
                ) from error

        document.close()
        return text

    except (ValueError, RuntimeError):
        raise
    except Exception as error:
        raise ValueError(f"Could not read PDF: {error}") from error


def extract_report_text(file_bytes: bytes, filename: str) -> tuple[str, str]:
    extension = Path(filename).suffix.lower()

    if extension not in {".pdf", ".jpg", ".jpeg", ".png"}:
        raise ValueError("Only PDF, JPG, JPEG and PNG files are supported.")

    if not file_bytes:
        raise ValueError("Uploaded file is empty.")

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("File size must not exceed 10 MB.")

    if extension == ".pdf":
        return extract_text_from_pdf(file_bytes), "PDF text/OCR"

    return extract_text_from_image(file_bytes), "Image OCR"


def parse_feature_value(text: str, aliases: list[str]):
    """
    Finds values in common report formats such as:
    Glucose: 126 mg/dL
    Hemoglobin 13.5
    Gender: Male
    """

    value_pattern = (
        r"([-+]?\d+(?:\.\d+)?"
        r"|not\s+present"
        r"|non\s+reactive"
        r"|negative"
        r"|positive"
        r"|normal"
        r"|abnormal"
        r"|present"
        r"|male"
        r"|female"
        r"|yes"
        r"|no)"
    )

    for alias in sorted(aliases, key=len, reverse=True):
        alias_pattern = re.escape(alias).replace(r"\ ", r"\s+")

        pattern = (
            r"(?<![A-Za-z0-9])"
            + alias_pattern
            + r"(?![A-Za-z0-9])"
            + r"\s*(?:[:=]\s*|\s+)"
            + value_pattern
        )

        match = re.search(pattern, text, flags=re.IGNORECASE)

        if match:
            raw_value = match.group(1).strip()

            try:
                number = float(raw_value)
                return int(number) if number.is_integer() else number
            except ValueError:
                return raw_value.lower().replace(" ", "")

    return None


def extract_medical_values(
    disease: str,
    file_bytes: bytes,
    filename: str,
) -> dict:
    disease = disease.lower().strip()

    artifacts = load_disease_artifacts(disease)
    model_features = artifacts["input_features"]

    text, extraction_method = extract_report_text(
        file_bytes,
        filename,
    )

    if not text.strip():
        raise ValueError(
            "No readable text was found. Try a clearer PDF or image."
        )

    extracted_values = {}
    missing_features = []

    for feature in model_features:
        normalized_feature = normalize_name(feature)

        aliases = FEATURE_ALIASES.get(
            normalized_feature,
            [str(feature)],
        )

        value = parse_feature_value(text, aliases)

        if value is None:
            missing_features.append(feature)
        else:
            extracted_values[feature] = value

    return {
        "disease": disease,
        "extraction_method": extraction_method,
        "extracted_values": extracted_values,
        "extracted_count": len(extracted_values),
        "missing_features": missing_features,
        "total_features": len(model_features),
        "message": (
            "Values extracted. Please verify every value before prediction."
            if extracted_values
            else "No matching model features were detected. Please enter values manually."
        ),
    }
