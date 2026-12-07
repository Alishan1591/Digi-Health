
from pydantic import BaseModel, Field
from typing import Any, Optional
from datetime import datetime


class PredictionRequest(BaseModel):

    features: dict[str, Any] = Field(
        ...,
        description="Disease-specific input features"
    )


class PredictionResponse(BaseModel):

    id: int

    disease: str

    prediction_code: int

    prediction_label: str

    risk_probability: Optional[float] = None

    model_name: str

    shap_explanation: Optional[list[dict]] = None

    lime_explanation: Optional[list[dict]] = None

    message: str

    created_at: datetime


class PredictionHistoryItem(BaseModel):

    id: int

    disease: str

    prediction_code: int

    prediction_label: str

    risk_probability: Optional[float] = None

    model_name: str

    created_at: datetime
