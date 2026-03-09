from app.ai.vector_search_service import VectorSearchService
from app.ai.openai_client import client
from app.core.config import settings

class CodingService:

    def __init__(self):
        self.search = VectorSearchService()

    async def generate_codes(self, soap_note):

        context_docs = await self.search.search(soap_note)

        context = "\n".join(
            doc["metadata"]["description"]
            for doc in context_docs
        )

        prompt = f"""
        Use this medical knowledge:

        {context}

        SOAP note:

        {soap_note}

        Return ONLY valid JSON (no extra text, no markdown) in this exact format:
        {{"icd10": [{{"code": "X00.0", "description": "Description"}}], "cpt": [{{"code": "00000", "description": "Description"}}]}}
        """

        response = client.chat.completions.create(
            model=settings.MODEL,
            messages=[
                {"role": "system", "content": "Medical coding assistant"},
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content