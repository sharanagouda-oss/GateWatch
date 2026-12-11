
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database import Base


class EntryLog(Base):
    __tablename__ = "entry_logs"

    entry_id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.vehicle_id"), nullable=True)
    detected_plate = Column(String(20), index=True)
    vehicle_type = Column(String(30))
    image_path = Column(String(500))
    entry_status = Column(String(30), nullable=False)
    entry_timestamp = Column(DateTime(timezone=True), server_default=func.now())
