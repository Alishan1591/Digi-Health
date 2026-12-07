
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)

from backend.app.database.connection import SessionLocal
from backend.app.models.user import User
from backend.app.models.prediction import DiseasePrediction
from backend.app.routes.auth import get_current_user


router = APIRouter(
    prefix="/api/predictions",
    tags=["Medical Reports"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def safe_text(value):
    if value is None:
        return "N/A"
    return escape(str(value))


def format_probability(value):
    if value is None:
        return "Not available"

    try:
        number = float(value)

        if 0 <= number <= 1:
            return f"{number * 100:.2f}%"

        return f"{number:.2f}"

    except (ValueError, TypeError):
        return safe_text(value)


def build_report(prediction, patient):
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=21,
        leading=26,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#552D55"),
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SectionTitleCustom",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#713D69"),
        spaceBefore=12,
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="SmallTextCustom",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11
    ))

    story = []

    # Header
    story.append(Paragraph(
        "EXPLAINABLE AI",
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "Disease Prediction Report",
        styles["Heading2"]
    ))

    story.append(HRFlowable(
        width="100%",
        thickness=1,
        color=colors.HexColor("#C58AAE")
    ))

    story.append(Spacer(1, 12))

    # Patient details
    story.append(Paragraph(
        "1. Patient Information",
        styles["SectionTitleCustom"]
    ))

    patient_data = [
        ["Patient Name", safe_text(patient.full_name)],
        ["Email", safe_text(patient.email)],
        ["Report ID", str(prediction.id)],
        ["Report Date", safe_text(prediction.created_at)],
    ]

    patient_table = Table(
        patient_data,
        colWidths=[45 * mm, 115 * mm]
    )

    patient_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1),
         colors.HexColor("#F3EAF2")),
        ("TEXTCOLOR", (0, 0), (0, -1),
         colors.HexColor("#552D55")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(patient_table)

    # Prediction result
    story.append(Paragraph(
        "2. Prediction Summary",
        styles["SectionTitleCustom"]
    ))

    prediction_data = [
        ["Disease", safe_text(prediction.disease.title())],
        ["Model Used", safe_text(prediction.model_name)],
        ["Prediction", safe_text(prediction.prediction_label)],
        ["Prediction Code", str(prediction.prediction_code)],
        ["Risk Probability", format_probability(
            prediction.risk_probability
        )]
    ]

    result_table = Table(
        prediction_data,
        colWidths=[45 * mm, 115 * mm]
    )

    result_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1),
         colors.HexColor("#F3EAF2")),
        ("TEXTCOLOR", (0, 0), (0, -1),
         colors.HexColor("#552D55")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(result_table)

    # Input features
    story.append(Paragraph(
        "3. Submitted Health Parameters",
        styles["SectionTitleCustom"]
    ))

    input_data = prediction.input_data or {}

    feature_rows = [["Parameter", "Submitted Value"]]

    for key, value in input_data.items():
        feature_rows.append([
            safe_text(key),
            safe_text(value)
        ])

    feature_table = Table(
        feature_rows,
        colWidths=[85 * mm, 75 * mm],
        repeatRows=1
    )

    feature_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#713D69")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(feature_table)

    # SHAP
    story.append(Paragraph(
        "4. SHAP Explanation",
        styles["SectionTitleCustom"]
    ))

    shap_data = prediction.shap_explanation or []

    shap_rows = [["Feature", "SHAP Value", "Importance"]]

    for item in shap_data[:10]:
        shap_rows.append([
            safe_text(item.get("feature", "N/A")),
            safe_text(item.get("shap_value", "N/A")),
            safe_text(item.get("importance", "N/A"))
        ])

    if len(shap_rows) == 1:
        shap_rows.append(["No explanation available", "-", "-"])

    shap_table = Table(
        shap_rows,
        colWidths=[75 * mm, 42 * mm, 43 * mm],
        repeatRows=1
    )

    shap_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#713D69")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(shap_table)

    # LIME
    story.append(Paragraph(
        "5. LIME Explanation",
        styles["SectionTitleCustom"]
    ))

    lime_data = prediction.lime_explanation or []

    lime_rows = [["Feature / Condition", "Weight"]]

    for item in lime_data[:10]:
        lime_rows.append([
            safe_text(item.get("feature", "N/A")),
            safe_text(item.get("weight", "N/A"))
        ])

    if len(lime_rows) == 1:
        lime_rows.append(["No explanation available", "-"])

    lime_table = Table(
        lime_rows,
        colWidths=[110 * mm, 50 * mm],
        repeatRows=1
    )

    lime_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#713D69")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(lime_table)

    # Disclaimer
    story.append(Spacer(1, 16))

    story.append(Paragraph(
        "IMPORTANT MEDICAL DISCLAIMER",
        styles["SectionTitleCustom"]
    ))

    disclaimer = (
        "This report is generated by an academic AI-based research "
        "and decision-support prototype. The prediction is not a "
        "medical diagnosis and must not replace professional medical "
        "evaluation, laboratory testing, or advice from a qualified "
        "healthcare professional. Model predictions may contain errors."
    )

    story.append(Paragraph(
        disclaimer,
        styles["SmallTextCustom"]
    ))

    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "Generated by Explainable AI-Based Disease Prediction System",
        styles["SmallTextCustom"]
    ))

    document.build(story)

    buffer.seek(0)
    return buffer


@router.get("/{prediction_id}/report")
def download_prediction_report(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    prediction = (
        db.query(DiseasePrediction)
        .filter(DiseasePrediction.id == prediction_id)
        .first()
    )

    if not prediction:
        raise HTTPException(
            status_code=404,
            detail="Prediction record not found."
        )

    # Patients can download only their own reports.
    # Admin can access all reports.
    if (
        current_user.role != "admin"
        and prediction.patient_id != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access this report."
        )

    pdf_buffer = build_report(
        prediction,
        current_user if prediction.patient_id == current_user.id
        else db.query(User).filter(
            User.id == prediction.patient_id
        ).first()
    )

    filename = f"disease_prediction_report_{prediction.id}.pdf"

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )
