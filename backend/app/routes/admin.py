
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.resident import Resident
from app.models.vehicle import Vehicle
from app.auth.dependencies import require_role

router = APIRouter(prefix="/api/admin", tags=["Admin"])


class Decision(BaseModel):
    decision: str
    notes: str | None = Field(default=None, max_length=1000)


@router.get("/pending-residents")
def pending_residents(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):
    return db.query(Resident).filter(
        Resident.verification_status == "pending"
    ).order_by(Resident.created_at.desc()).all()


@router.post("/residents/{resident_id}/decision")
def resident_decision(
    resident_id: int,
    data: Decision,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):
    if data.decision not in ("approved", "rejected"):
        raise HTTPException(400, "Decision must be approved or rejected")

    resident = db.query(Resident).filter(
        Resident.resident_id == resident_id
    ).with_for_update().first()

    if not resident:
        raise HTTPException(404, "Resident not found")

    if resident.verification_status != "pending":
        raise HTTPException(409, "Resident has already been reviewed")

    if data.decision == "rejected" and not data.notes:
        raise HTTPException(400, "Provide a rejection reason")

    resident.verification_status = data.decision
    resident.verification_notes = data.notes
    resident.verified_by = admin.user_id
    resident.verified_at = datetime.now(timezone.utc)

    db.commit()

    return {
        "message": f"Resident {data.decision}",
        "resident_id": resident_id,
        "verification_status": resident.verification_status
    }


@router.get("/pending-vehicles")
def pending_vehicles(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):
    return db.query(Vehicle).filter(
        Vehicle.approval_status == "pending"
    ).order_by(Vehicle.vehicle_id.desc()).all()


@router.post("/vehicles/{vehicle_id}/decision")
def vehicle_decision(
    vehicle_id: int,
    data: Decision,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):
    if data.decision not in ("approved", "rejected"):
        raise HTTPException(400, "Decision must be approved or rejected")

    vehicle = db.query(Vehicle).filter(
        Vehicle.vehicle_id == vehicle_id
    ).with_for_update().first()

    if not vehicle:
        raise HTTPException(404, "Vehicle not found")

    if vehicle.approval_status != "pending":
        raise HTTPException(409, "Vehicle has already been reviewed")

    resident = db.query(Resident).filter(
        Resident.resident_id == vehicle.resident_id
    ).first()

    if data.decision == "approved":
        if not resident or resident.verification_status != "approved":
            raise HTTPException(
                409,
                "The vehicle owner must be an approved resident"
            )

    if data.decision == "rejected" and not data.notes:
        raise HTTPException(400, "Provide a rejection reason")

    vehicle.approval_status = data.decision
    vehicle.approved_by = admin.user_id
    vehicle.approved_at = datetime.now(timezone.utc)

    db.commit()

    return {
        "message": f"Vehicle {data.decision}",
        "vehicle_id": vehicle_id,
        "approval_status": vehicle.approval_status
    }


@router.get("/stats")
def admin_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):
    return {
        "pending_residents": db.query(Resident).filter(
            Resident.verification_status == "pending"
        ).count(),
        "approved_residents": db.query(Resident).filter(
            Resident.verification_status == "approved"
        ).count(),
        "pending_vehicles": db.query(Vehicle).filter(
            Vehicle.approval_status == "pending"
        ).count(),
        "approved_vehicles": db.query(Vehicle).filter(
            Vehicle.approval_status == "approved"
        ).count()
    }
