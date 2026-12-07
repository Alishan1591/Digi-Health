
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Date
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(120), nullable=False)

    email = Column(String(255), unique=True, index=True, nullable=False)

    phone = Column(String(20), nullable=True)

    date_of_birth = Column(Date, nullable=True)

    hashed_password = Column(String(255), nullable=True)

    role = Column(String(20), nullable=False, default="patient")

    is_active = Column(Boolean, nullable=False, default=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
