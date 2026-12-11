
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.resident import Resident
from app.schemas.resident import ResidentRegister, ResidentResponse
from app.auth.security import hash_password
from app.auth.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/residents", tags=["Residents"])


@router.post("/register", status_code=201)
def register_resident(data: ResidentRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(409, "Username already exists")

    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        role="resident",
        is_active=True
    )

    db.add(user)
    db.flush()

    resident = Resident(
        user_id=user.user_id,
        name=data.name,
        flat_number=data.flat_number,
        phone_number=data.phone_number,
        verification_status="pending"
    )

    db.add(resident)
    db.commit()
    db.refresh(resident)

    return {
        "message": "Registration submitted. Await admin verification.",
        "resident_id": resident.resident_id,
        "verification_status": resident.verification_status
    }


@router.get("/me")
def my_resident_profile(
    user: User = Depends(require_role("resident")),
    db: Session = Depends(get_db)
):
    resident = db.query(Resident).filter(
        Resident.user_id == user.user_id
    ).first()

    if not resident:
        raise HTTPException(404, "Resident profile not found")

    return resident


@router.get("/me/status")
def my_status(
    user: User = Depends(require_role("resident")),
    db: Session = Depends(get_db)
):
    resident = db.query(Resident).filter(
        Resident.user_id == user.user_id
    ).first()

    if not resident:
        raise HTTPException(404, "Resident profile not found")

    return {
        "resident_id": resident.resident_id,
        "verification_status": resident.verification_status,
        "verification_notes": resident.verification_notes
    }


# Admin-only directory
@router.get("", response_model=list[ResidentResponse])
def get_residents(
    db: Session = Depends(get_db),
    user: User = Depends(require_role("admin"))
):
    return db.query(Resident).order_by(
        Resident.resident_id.desc()
    ).all()


@router.get("/{resident_id}", response_model=ResidentResponse)
def get_resident(
    resident_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_role("admin"))
):
    resident = db.query(Resident).filter(
        Resident.resident_id == resident_id
    ).first()

    if not resident:
        raise HTTPException(404, "Resident not found")

    return resident
