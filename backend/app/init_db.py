from app.database import Base, engine
from app.models import (
    User,
    Resident,
    Vehicle,
    EntryLog,
    UnknownVehicle,
    SecurityAlert
)

def initialize_database():
    Base.metadata.create_all(bind=engine)
    print("GateWatch database tables created successfully!")

if __name__ == "__main__":
    initialize_database()