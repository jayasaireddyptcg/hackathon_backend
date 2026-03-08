import uuid

from app.models.note import Note
from app.repositories.note_repo import NoteRepository
from app.jobs.soap_job import SOAPJob
from app.workers.tasks import generate_soap

class NoteService:

    def __init__(self):
        self.repo = NoteRepository()
        self.soap_job = SOAPJob()

    async def create_note(
        self,
        db,
        payload,
        doctor_id,
        tenant_id
    ):

        note = Note(
            id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            encounter_id=payload.encounter_id,
            doctor_id=doctor_id,
            input_type=payload.input_type,
            text_content=payload.text_content,
            status="pending"
        )

        # save note
        note = await self.repo.create(db, note)

        # trigger AI SOAP generation
        await self.soap_job.run(db, note)

        return note


    async def get_note(self, db, note_id):
        return await self.repo.get_by_id(db, note_id)