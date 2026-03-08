from app.infrastructure.vector.pinecone_client import index
from app.ai.embedding_service import EmbeddingService

embedder = EmbeddingService()

data = [
    {"code": "R51", "description": "Headache"},
    {"code": "J02.9", "description": "Acute pharyngitis"},
]

for item in data:

    embedding = await embedder.embed(item["description"])

    index.upsert([
        {
            "id": item["code"],
            "values": embedding,
            "metadata": item
        }
    ])