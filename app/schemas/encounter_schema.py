from pydantic import BaseModel
from datetime import datetime


class EncounterCreate(BaseModel):
    patient_id: str
    encounter_type: str
    # outpatient | inpatient | telehealth


class EncounterResponse(BaseModel):
    id: str
    patient_id: str
    doctor_id: str
    encounter_type: str
    status: str
    started_at: datetime | None = None
    ended_at: datetime | None = None

    class Config:
        from_attributes = True