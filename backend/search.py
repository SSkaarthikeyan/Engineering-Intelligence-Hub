from backend.qdrant_manager import create_collection
from backend.embeddings import embedding_model


def search_documents(question):

    client = create_collection()

    query_vector = embedding_model.encode(
        question
    ).tolist()

    results = client.query_points(
        collection_name="engineering_docs",
        query=query_vector,
        limit=3
    )

    return results.points