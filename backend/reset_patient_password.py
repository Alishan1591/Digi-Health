
from backend.app.database.connection import SessionLocal
from backend.app.models.user import User
from backend.app.core.security import hash_password


EMAIL = "patient@example.com"
NEW_PASSWORD = "Patient@123"


db = SessionLocal()

try:
    user = db.query(User).filter(
        User.email == EMAIL
    ).first()

    if not user:
        print("Patient account not found.")
    else:
        user.hashed_password = hash_password(NEW_PASSWORD)

        db.commit()

        print("Patient password reset successfully!")
        print("Email:", EMAIL)
        print("Password:", NEW_PASSWORD)

except Exception as error:
    db.rollback()
    print("Password reset failed:", error)

finally:
    db.close()
