from app.infrastructure.vector.pinecone_client import index
from app.ai.embedding_service import EmbeddingService


class VectorSearchService:

    def __init__(self):
        self.embedder = EmbeddingService()

    async def search(self, query: str):
        try:
            embedding = await self.embedder.embed(query)
            result = index.query(
                vector=embedding,
                top_k=5,
                include_metadata=True
            )
            return result["matches"]
        except Exception:
            return []