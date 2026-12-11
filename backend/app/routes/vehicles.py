
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.resident import Resident
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate, VehicleResponse
from app.auth.dependencies import require_role

router = APIRouter(prefix="/api/vehicles", tags=["Vehicles"])


@router.post("", response_model=VehicleResponse, status_code=201)
def create_vehicle(
    data: VehicleCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role("resident"))
):
    resident = db.query(Resident).filter(
        Resident.user_id == user.user_id
    ).first()

    if not resident:
        raise HTTPException(404, "Resident profile not found")

    if resident.verification_status != "approved":
        raise HTTPException(
            403,
            "Your resident account must be approved before registering vehicles"
        )

    plate = data.registration_number.strip().upper()

    existing = db.query(Vehicle).filter(
        Vehicle.registration_number == plate
    ).first()

    if existing:
        raise HTTPException(409, "Vehicle already registered")

    vehicle = Vehicle(
        resident_id=resident.resident_id,
        registration_number=plate,
        vehicle_type=data.vehicle_type,
        manufacturer=data.manufacturer,
        model=data.model,
        colour=data.colour,
        vehicle_image=data.vehicle_image,
        approval_status="pending"
    )

    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)

    return vehicle


@router.get("/me")
def my_vehicles(
    db: Session = Depends(get_db),
    user: User = Depends(require_role("resident"))
):
    resident = db.query(Resident).filter(
        Resident.user_id == user.user_id
    ).first()

    if not resident:
        raise HTTPException(404, "Resident profile not found")

    return db.query(Vehicle).filter(
        Vehicle.resident_id == resident.resident_id
    ).all()


@router.get("", response_model=list[VehicleResponse])
def get_vehicles(
    db: Session = Depends(get_db),
    user: User = Depends(require_role("admin", "security"))
):
    return db.query(Vehicle).order_by(
        Vehicle.vehicle_id.desc()
    ).all()


@router.get("/plate/{registration_number}")
def get_vehicle_by_plate(
    registration_number: str,
    db: Session = Depends(get_db),
    user: User = Depends(require_role("admin", "security"))
):
    plate = registration_number.strip().upper()

    vehicle = db.query(Vehicle).filter(
        Vehicle.registration_number == plate,
        Vehicle.approval_status == "approved"
    ).first()

    if not vehicle:
        raise HTTPException(404, "No approved vehicle found")

    return vehicle
