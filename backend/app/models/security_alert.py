
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database import Base


class SecurityAlert(Base):
    __tablename__ = "security_alerts"

    alert_id = Column(Integer, primary_key=True, index=True)
    unknown_id = Column(Integer, ForeignKey("unknown_vehicles.unknown_id"), nullable=False)
    alert_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    alert_status = Column(String(30), default="unread", nullable=False)
