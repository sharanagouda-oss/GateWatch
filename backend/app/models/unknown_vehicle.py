
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class UnknownVehicle(Base):
    __tablename__ = "unknown_vehicles"

    unknown_id = Column(Integer, primary_key=True, index=True)
    detected_plate = Column(String(20), index=True)
    vehicle_type = Column(String(30))
    captured_image = Column(String(500))
    detection_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    verification_status = Column(String(30), default="pending", nullable=False)
    security_notes = Column(Text)
