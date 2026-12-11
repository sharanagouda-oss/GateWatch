
from pydantic import BaseModel, ConfigDict, Field

class VehicleCreate(BaseModel):
    registration_number: str = Field(min_length=4, max_length=20)
    vehicle_type: str = Field(min_length=2, max_length=30)
    manufacturer: str | None = None
    model: str | None = None
    colour: str | None = None
    vehicle_image: str | None = None

class VehicleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    vehicle_id: int
    resident_id: int
    registration_number: str
    vehicle_type: str
    manufacturer: str | None = None
    model: str | None = None
    colour: str | None = None
    vehicle_image: str | None = None
    approval_status: str
