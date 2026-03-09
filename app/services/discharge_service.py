from app.ai.openai_client import client
from app.core.config import settings

class DischargeService:

    async def generate_summary(self, soap):

        prompt = f"""
        Generate a hospital discharge summary.

        SOAP:
        {soap}

        Include:
        diagnosis
        hospital course
        medications
        follow-up instructions
        """

        response = client.chat.completions.create(
            model=settings.MODEL,
            messages=[
                {"role": "system", "content": "Hospital discharge assistant"},
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content