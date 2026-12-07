from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    UploadFile,
    File,
)

from sqlalchemy.orm import Session

from backend.app.database.connection import get_db

from backend.app.models.user import User
from backend.app.models.prediction import DiseasePrediction

from backend.app.routes.auth import get_current_user

from backend.app.schemas.prediction import (
    PredictionRequest,
    PredictionResponse,
)

from backend.app.services.prediction_service import (
    predict_disease,
    get_disease_schema,
    DISEASE_CONFIG,
)

from backend.app.services.document_extraction_service import (
    extract_medical_values,
)


router = APIRouter(
    prefix="/api/predictions",
    tags=["Disease Predictions"],
)


# --------------------------------------------------
# DISEASE INPUT SCHEMA
# --------------------------------------------------

@router.get("/schema/{disease}")
def disease_input_schema(
    disease: str,
    current_user: User = Depends(get_current_user),
):
    disease = disease.lower().strip()

    if disease not in DISEASE_CONFIG:
        raise HTTPException(
            status_code=404,
            detail="Unsupported disease",
        )

    try:
        return get_disease_schema(disease)

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to load disease schema: {str(error)}",
        )


# --------------------------------------------------
# UPLOAD MEDICAL REPORT AND EXTRACT VALUES
# --------------------------------------------------

@router.post("/extract/{disease}")
async def extract_report_values(
    disease: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    disease = disease.lower().strip()

    if disease not in DISEASE_CONFIG:
        raise HTTPException(
            status_code=404,
            detail="Unsupported disease",
        )

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Please select a file.",
        )

    try:
        file_bytes = await file.read()

        result = extract_medical_values(
            disease=disease,
            file_bytes=file_bytes,
            filename=file.filename,
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document extraction failed: {str(error)}",
        )

    finally:
        await file.close()


# --------------------------------------------------
# MAKE DISEASE PREDICTION
# --------------------------------------------------

@router.post(
    "/{disease}",
    response_model=PredictionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_prediction(
    disease: str,
    request: PredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    disease = disease.lower().strip()

    if disease not in DISEASE_CONFIG:
        raise HTTPException(
            status_code=404,
            detail="Unsupported disease",
        )

    try:
        result = predict_disease(
            disease,
            request.features,
        )

        probability_value = result["risk_probability"]

        prediction_record = DiseasePrediction(
            patient_id=current_user.id,
            disease=result["disease"],
            prediction_code=result["prediction_code"],
            prediction_label=result["prediction_label"],
            risk_probability=(
                str(probability_value)
                if probability_value is not None
                else None
            ),
            input_data=result["input_data"],
            shap_explanation=result["shap_explanation"],
            lime_explanation=result["lime_explanation"],
            model_name=result["model_name"],
        )

        db.add(prediction_record)
        db.commit()
        db.refresh(prediction_record)

        return {
            "id": prediction_record.id,
            "disease": prediction_record.disease,
            "prediction_code": prediction_record.prediction_code,
            "prediction_label": prediction_record.prediction_label,
            "risk_probability": probability_value,
            "model_name": prediction_record.model_name,
            "shap_explanation": prediction_record.shap_explanation,
            "lime_explanation": prediction_record.lime_explanation,
            "message": "Prediction generated successfully",
            "created_at": prediction_record.created_at,
        }

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=422,
            detail=str(error),
        )

    except FileNotFoundError as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(error),
        )

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}",
        )


# --------------------------------------------------
# PATIENT PREDICTION HISTORY
# --------------------------------------------------

@router.get("/history")
def patient_prediction_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    records = (
        db.query(DiseasePrediction)
        .filter(
            DiseasePrediction.patient_id == current_user.id
        )
        .order_by(
            DiseasePrediction.created_at.desc()
        )
        .all()
    )

    return [
        {
            "id": record.id,
            "disease": record.disease,
            "prediction_code": record.prediction_code,
            "prediction_label": record.prediction_label,
            "risk_probability": (
                float(record.risk_probability)
                if record.risk_probability is not None
                else None
            ),
            "model_name": record.model_name,
            "created_at": record.created_at,
        }
        for record in records
    ]


# --------------------------------------------------
# SINGLE PREDICTION DETAIL
# --------------------------------------------------

@router.get("/{prediction_id}/detail")
def prediction_detail(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    record = (
        db.query(DiseasePrediction)
        .filter(
            DiseasePrediction.id == prediction_id,
            DiseasePrediction.patient_id == current_user.id,
        )
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Prediction not found",
        )

    return {
        "id": record.id,
        "disease": record.disease,
        "prediction_code": record.prediction_code,
        "prediction_label": record.prediction_label,
        "risk_probability": (
            float(record.risk_probability)
            if record.risk_probability is not None
            else None
        ),
        "input_data": record.input_data,
        "shap_explanation": record.shap_explanation,
        "lime_explanation": record.lime_explanation,
        "model_name": record.model_name,
        "created_at": record.created_at,
    }


# --------------------------------------------------
# ADMIN: ALL PREDICTIONS
# --------------------------------------------------

@router.get("/admin/all")
def admin_all_predictions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required",
        )

    records = (
        db.query(DiseasePrediction)
        .order_by(
            DiseasePrediction.created_at.desc()
        )
        .all()
    )

    return [
        {
            "id": record.id,
            "patient_id": record.patient_id,
            "disease": record.disease,
            "prediction_label": record.prediction_label,
            "model_name": record.model_name,
            "created_at": record.created_at,
        }
        for record in records
    ]