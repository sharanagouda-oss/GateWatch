from getpass import getpass

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.user import User
from app.auth.security import hash_password


def create_admin():
    db: Session = SessionLocal()

    try:
        print("\n===== GateWatch Admin Setup =====")

        username = input("Enter admin username: ").strip()

        if not username:
            print("Username cannot be empty.")
            return

        existing = db.query(User).filter(
            User.username == username
        ).first()

        if existing:
            print("This username already exists.")
            return

        password = getpass("Enter admin password: ")
        confirm_password = getpass("Confirm admin password: ")

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        admin = User(
            username=username,
            password_hash=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("\nAdmin account created successfully!")

    except Exception as error:
        db.rollback()
        print("Could not create admin account:", error)

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()