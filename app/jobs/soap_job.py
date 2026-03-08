import json

from app.ai.ai_service import AIService
from app.repositories.note_repo import NoteRepository
from app.jobs.coding_job import CodingJob


class SOAPJob:

    def __init__(self):
        self.ai = AIService()
        self.repo = NoteRepository()
        self.coding_job = CodingJob()

    async def run(self, db, note):

        try:

            # 1️⃣ Generate SOAP
            soap = await self.ai.generate_soap(note.text_content)

            data = json.loads(soap)

            note.soap_subjective = data.get("subjective")
            note.soap_objective = data.get("objective")
            note.soap_assessment = data.get("assessment")
            note.soap_plan = data.get("plan")

            note.status = "review"

            await db.commit()

            # 2️⃣ Trigger coding job after SOAP success
            await self.coding_job.run(db, note)

        except Exception as e:

            note.status = "failed"
            await db.commit()