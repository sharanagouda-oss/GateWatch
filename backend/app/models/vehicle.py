from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime
)
from sqlalchemy.sql import func

from app.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    vehicle_id = Column(Integer, primary_key=True, index=True)

    resident_id = Column(
        Integer,
        ForeignKey("residents.resident_id"),
        nullable=False
    )

    registration_number = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    vehicle_type = Column(String(30), nullable=False)
    manufacturer = Column(String(100))
    model = Column(String(100))
    colour = Column(String(50))
    vehicle_image = Column(String(500))

    approval_status = Column(
        String(20),
        nullable=False,
        default="pending"
    )

    approved_by = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=True
    )

    approved_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )