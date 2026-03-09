from pydantic import BaseModel


class NoteCreate(BaseModel):

    encounter_id: str
    input_type: str
    text_content: str | None = None


class NoteResponse(BaseModel):

    id: str
    encounter_id: str
    status: str
    soap_subjective: str | None = None
    soap_objective: str | None = None
    soap_assessment: str | None = None
    soap_plan: str | None = None

    class Config:
        from_attributes = True