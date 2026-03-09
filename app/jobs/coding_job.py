import json
import re

from app.ai.coding_service import CodingService
from app.models.coding import Coding


def extract_json(text):
    text = text.strip()
    match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', text)
    if match:
        text = match.group(1)
    return json.loads(text)


class CodingJob:

    def __init__(self):
        self.ai = CodingService()

    async def run(self, db, note):

        try:
            soap = f"""
            Subjective: {note.soap_subjective}
            Objective: {note.soap_objective}
            Assessment: {note.soap_assessment}
            Plan: {note.soap_plan}
            """

            result = await self.ai.generate_codes(soap)

            data = extract_json(result)

            for icd in data.get("icd10", []):

                db.add(
                    Coding(
                        note_id=note.id,
                        code_type="ICD10",
                        code=icd["code"],
                        description=icd["description"],
                        confidence="ai"
                    )
                )

            for cpt in data.get("cpt", []):

                db.add(
                    Coding(
                        note_id=note.id,
                        code_type="CPT",
                        code=cpt["code"],
                        description=cpt["description"],
                        confidence="ai"
                    )
                )

            await db.commit()

        except Exception:
            pass