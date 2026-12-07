
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.user import User
from backend.app.routes.auth import get_current_user


router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"]
)


@router.get("/users")
def get_all_patients(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Only admin can access this endpoint.
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    patients = (
        db.query(User)
        .filter(User.role == "patient")
        .order_by(User.created_at.desc())
        .all()
    )

    return [
        {
            "id": patient.id,
            "full_name": patient.full_name,
            "email": patient.email,
            "phone": patient.phone,
            "role": patient.role,
            "is_active": patient.is_active,
            "created_at": patient.created_at
        }
        for patient in patients
    ]
