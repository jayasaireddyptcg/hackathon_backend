from pydantic import BaseModel
from datetime import date


class PatientCreate(BaseModel):
    mrn: str
    first_name: str
    last_name: str
    gender: str
    date_of_birth: date
    phone: str | None = None
    email: str | None = None
    address: str | None = None


class PatientResponse(BaseModel):
    id: str
    mrn: str
    first_name: str
    last_name: str
    gender: str
    date_of_birth: date

    class Config:
        from_attributes = True