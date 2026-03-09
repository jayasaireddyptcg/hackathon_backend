from app.ai.openai_client import client
from app.core.config import settings

class AIService:

    async def generate_soap(self, text: str):

        prompt = f"""
        Convert the following clinical note into SOAP format.

        Note:
        {text}

        Return JSON with:
        subjective
        objective
        assessment
        plan
        """

        response = client.chat.completions.create(
            model=settings.MODEL,
            messages=[
                {"role": "system", "content": "You are a medical documentation assistant."},
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content