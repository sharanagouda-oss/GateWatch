from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func

from app.database import Base


class Resident(Base):
    __tablename__ = "residents"

    resident_id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        unique=True,
        nullable=True
    )

    name = Column(String(150), nullable=False)
    flat_number = Column(String(30), nullable=False)
    phone_number = Column(String(20), nullable=False)

    verification_status = Column(
        String(20),
        nullable=False,
        default="pending"
    )

    verification_notes = Column(Text, nullable=True)

    verified_by = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=True
    )

    verified_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )