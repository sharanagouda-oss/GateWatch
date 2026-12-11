
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter, Depends, HTTPException,
    UploadFile, File, Form
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth.dependencies import require_role
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.entry_log import EntryLog
from app.models.unknown_vehicle import UnknownVehicle
from app.models.security_alert import SecurityAlert


router = APIRouter(
    prefix="/api/security",
    tags=["Security Monitoring"]
)

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_IMAGE_SIZE = 8 * 1024 * 1024


def save_image(filename: str, content: bytes):
    image_path = UPLOAD_DIR / filename
    image_path.write_bytes(content)
    return image_path


@router.post("/detect")
async def detect_vehicle(
    detected_plate: str = Form(...),
    vehicle_type: str = Form("Unknown"),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin", "security"))
):
    """
    MVP detection endpoint.

    The plate is manually entered for testing.
    Automatic OCR and YOLO will be integrated later.
    """

    plate = detected_plate.strip().upper()

    if not plate or len(plate) > 20:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid number plate"
        )

    extension = Path(image.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Upload a JPG, JPEG, PNG or WEBP image"
        )

    content = await image.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty"
        )

    if len(content) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 8 MB"
        )

    filename = f"{uuid4().hex}{extension}"
    save_image(filename, content)

    image_path = f"uploads/{filename}"

    vehicle = db.query(Vehicle).filter(
        Vehicle.registration_number == plate,
        Vehicle.approval_status == "approved"
    ).first()

    if vehicle:
        entry = EntryLog(
            vehicle_id=vehicle.vehicle_id,
            detected_plate=plate,
            vehicle_type=vehicle_type,
            image_path=image_path,
            entry_status="known"
        )

        db.add(entry)
        db.commit()
        db.refresh(entry)

        return {
            "result": "known",
            "message": "Approved registered vehicle detected",
            "detected_plate": plate,
            "vehicle_id": vehicle.vehicle_id,
            "resident_id": vehicle.resident_id,
            "entry_id": entry.entry_id,
            "image_url": f"/api/security/images/{filename}"
        }

    unknown = UnknownVehicle(
        detected_plate=plate,
        vehicle_type=vehicle_type,
        captured_image=image_path,
        verification_status="pending"
    )

    db.add(unknown)
    db.flush()

    alert = SecurityAlert(
        unknown_id=unknown.unknown_id,
        alert_status="unread"
    )

    entry = EntryLog(
        vehicle_id=None,
        detected_plate=plate,
        vehicle_type=vehicle_type,
        image_path=image_path,
        entry_status="unknown"
    )

    db.add(alert)
    db.add(entry)
    db.commit()

    db.refresh(unknown)
    db.refresh(alert)
    db.refresh(entry)

    return {
        "result": "unknown",
        "message": "Unregistered vehicle detected. Security alert generated.",
        "detected_plate": plate,
        "unknown_id": unknown.unknown_id,
        "alert_id": alert.alert_id,
        "entry_id": entry.entry_id,
        "image_url": f"/api/security/images/{filename}"
    }


@router.get("/entries")
def get_entries(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin", "security"))
):
    entries = db.query(EntryLog).order_by(
        EntryLog.entry_timestamp.desc()
    ).all()

    return [
        {
            "entry_id": item.entry_id,
            "detected_plate": item.detected_plate,
            "vehicle_type": item.vehicle_type,
            "entry_status": item.entry_status,
            "image_path": item.image_path,
            "entry_timestamp": (
                item.entry_timestamp.isoformat()
                if item.entry_timestamp else None
            )
        }
        for item in entries
    ]


@router.get("/unknown")
def get_unknown_vehicles(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin", "security"))
):
    records = db.query(UnknownVehicle).order_by(
        UnknownVehicle.detection_timestamp.desc()
    ).all()

    return [
        {
            "unknown_id": item.unknown_id,
            "detected_plate": item.detected_plate,
            "vehicle_type": item.vehicle_type,
            "verification_status": item.verification_status,
            "security_notes": item.security_notes,
            "captured_image": item.captured_image,
            "detection_timestamp": (
                item.detection_timestamp.isoformat()
                if item.detection_timestamp else None
            )
        }
        for item in records
    ]


@router.get("/alerts")
def get_alerts(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin", "security"))
):
    records = db.query(
        SecurityAlert, UnknownVehicle
    ).join(
        UnknownVehicle,
        SecurityAlert.unknown_id == UnknownVehicle.unknown_id
    ).order_by(
        SecurityAlert.alert_timestamp.desc()
    ).all()

    return [
        {
            "alert_id": alert.alert_id,
            "unknown_id": unknown.unknown_id,
            "detected_plate": unknown.detected_plate,
            "alert_status": alert.alert_status,
            "verification_status": unknown.verification_status,
            "alert_timestamp": (
                alert.alert_timestamp.isoformat()
                if alert.alert_timestamp else None
            )
        }
        for alert, unknown in records
    ]


@router.post("/alerts/{alert_id}/acknowledge")
def acknowledge_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin", "security"))
):
    alert = db.query(SecurityAlert).filter(
        SecurityAlert.alert_id == alert_id
    ).first()

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Security alert not found"
        )

    alert.alert_status = "acknowledged"
    db.commit()

    return {
        "message": "Alert acknowledged",
        "alert_id": alert.alert_id,
        "alert_status": alert.alert_status
    }


@router.get("/images/{filename}")
def get_captured_image(
    filename: str,
    current_user: User = Depends(require_role("admin", "security"))
):
    # Only serve generated filenames, never arbitrary paths.
    if Path(filename).name != filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    image_path = UPLOAD_DIR / filename

    if not image_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Captured image not found"
        )

    return FileResponse(image_path)
