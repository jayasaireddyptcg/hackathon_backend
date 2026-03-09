import uuid
from datetime import datetime

from app.models.encounter import Encounter
from app.repositories.encounter_repo import EncounterRepository


class EncounterService:

    def __init__(self):
        self.repo = EncounterRepository()


    async def create_encounter(
        self,
        db,
        payload,
        doctor_id,
        tenant_id
    ):

        encounter = Encounter(
            id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            patient_id=payload.patient_id,
            doctor_id=doctor_id,
            encounter_type=payload.encounter_type,
            status="scheduled",
            started_at=datetime.utcnow()
        )

        return await self.repo.create(db, encounter)


    async def get_encounter(self, db, encounter_id):

        return await self.repo.get_by_id(db, encounter_id)


    async def list_encounters(self, db):

        return await self.repo.list(db)