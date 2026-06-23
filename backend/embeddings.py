from sentence_transformers import SentenceTransformer

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


def create_embeddings(chunks):
    vectors = embedding_model.encode(
        chunks
    )

    return vectors