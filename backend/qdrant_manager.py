from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams


def create_collection():

    client = QdrantClient(
        path="qdrant_data"
    )

    collections = client.get_collections().collections
    names = [c.name for c in collections]

    if "engineering_docs" not in names:
        client.create_collection(
            collection_name="engineering_docs",
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            )
        )

    return client