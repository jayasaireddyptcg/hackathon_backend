import json

from app.ai.coding_service import CodingService
from app.models.coding import Coding


class CodingJob:

    def __init__(self):
        self.ai = CodingService()

    async def run(self, db, note):

        soap = f"""
        Subjective: {note.soap_subjective}
        Objective: {note.soap_objective}
        Assessment: {note.soap_assessment}
        Plan: {note.soap_plan}
        """

        result = await self.ai.generate_codes(soap)

        data = json.loads(result)

        for icd in data["icd10"]:

            db.add(
                Coding(
                    note_id=note.id,
                    code_type="ICD10",
                    code=icd["code"],
                    description=icd["description"],
                    confidence="ai"
                )
            )

        for cpt in data["cpt"]:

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