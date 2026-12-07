
from datetime import date

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    computed_field,
    field_validator
)
from typing import Optional


class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    phone: Optional[str] = Field(default=None, max_length=20)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class PatientProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=120
    )

    phone: Optional[str] = Field(
        default=None,
        max_length=20
    )

    date_of_birth: Optional[date] = None

    @field_validator("date_of_birth")
    @classmethod
    def validate_date_of_birth(cls, value):
        if value is not None and value > date.today():
            raise ValueError("Date of birth cannot be in the future")
        return value

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value):
        if value is not None and not value.strip():
            raise ValueError("Full name cannot be empty")
        return value.strip() if value is not None else value


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def age(self) -> Optional[int]:
        if not self.date_of_birth:
            return None

        today = date.today()

        return (
            today.year
            - self.date_of_birth.year
            - (
                (today.month, today.day)
                < (self.date_of_birth.month, self.date_of_birth.day)
            )
        )


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
