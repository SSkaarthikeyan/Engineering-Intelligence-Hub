from qdrant_client.models import PointStruct
from backend.qdrant_manager import create_collection
from backend.embeddings import embedding_model
import uuid


def index_documents(processed_chunks):

    client = create_collection()

    texts = [
        chunk["text"]
        for chunk in processed_chunks
    ]

    vectors = embedding_model.encode(
        texts
    )

    points = []

    for chunk, vector in zip(
        processed_chunks,
        vectors
    ):

        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vector.tolist(),
                payload={
                    "text": chunk["text"],
                    "source": chunk["source"],
                    "page": chunk["page"],
                    "chunk_id": chunk["chunk_id"]
                }
            )
        )

    client.upsert(
        collection_name="engineering_docs",
        points=points
    )

    return len(points)