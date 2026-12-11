
from pydantic import BaseModel, ConfigDict, Field

class ResidentRegister(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    flat_number: str = Field(min_length=1, max_length=30)
    phone_number: str = Field(min_length=7, max_length=20)
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=12, max_length=128)

class ResidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    resident_id: int
    name: str
    flat_number: str
    phone_number: str
    verification_status: str
    verification_notes: str | None = None
