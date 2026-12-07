
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    JSON
)
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class DiseasePrediction(Base):

    __tablename__ = "disease_predictions"

    id = Column(Integer, primary_key=True, index=True)

    patient_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    disease = Column(String(50), nullable=False)

    prediction_code = Column(Integer, nullable=False)

    prediction_label = Column(String(100), nullable=False)

    risk_probability = Column(String(30), nullable=True)

    input_data = Column(JSON, nullable=False)

    shap_explanation = Column(JSON, nullable=True)

    lime_explanation = Column(JSON, nullable=True)

    model_name = Column(String(100), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
