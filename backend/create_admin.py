
import getpass
from sqlalchemy.orm import Session

from backend.app.database.connection import SessionLocal, Base, engine
from backend.app.models.user import User
from backend.app.core.security import hash_password


def create_admin():
    Base.metadata.create_all(bind=engine)

    full_name = input("Admin full name: ").strip()
    email = input("Admin email: ").strip().lower()
    password = getpass.getpass("Admin password: ")
    confirm = getpass.getpass("Confirm password: ")

    if not full_name or not email:
        print("Name and email are required.")
        return

    if password != confirm:
        print("Passwords do not match.")
        return

    if len(password) < 12:
        print("Use an admin password with at least 12 characters.")
        return

    if len(password.encode("utf-8")) > 72:
        print("Password must not exceed 72 UTF-8 bytes.")
        return

    db: Session = SessionLocal()

    try:
        existing = db.query(User).filter(User.email == email).first()

        if existing:
            print("An account with this email already exists.")
            return

        admin = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()
        print("Admin account created successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
