import json
import re

from app.ai.ai_service import AIService
from app.repositories.note_repo import NoteRepository
from app.jobs.coding_job import CodingJob


def extract_json(text):
    text = text.strip()
    match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', text)
    if match:
        text = match.group(1)
    return json.loads(text)


class SOAPJob:

    def __init__(self):
        self.ai = AIService()
        self.repo = NoteRepository()
        self.coding_job = CodingJob()

    async def run(self, db, note):

        try:

            # 1️⃣ Generate SOAP
            soap = await self.ai.generate_soap(note.text_content)

            data = extract_json(soap)

            def to_str(v):
                if v is None:
                    return None
                if isinstance(v, (dict, list)):
                    return json.dumps(v, indent=2)
                return str(v)

            note.soap_subjective = to_str(data.get("subjective"))
            note.soap_objective = to_str(data.get("objective"))
            note.soap_assessment = to_str(data.get("assessment"))
            note.soap_plan = to_str(data.get("plan"))

            note.status = "review"

            await db.commit()

            # 2️⃣ Trigger coding job after SOAP success
            try:
                await self.coding_job.run(db, note)
            except Exception:
                pass

        except Exception as e:

            note.status = "failed"
            await db.commit()