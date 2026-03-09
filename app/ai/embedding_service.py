from app.ai.openai_client import client

class EmbeddingService:

    async def embed(self, text: str):

        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )

        return response.data[0].embedding