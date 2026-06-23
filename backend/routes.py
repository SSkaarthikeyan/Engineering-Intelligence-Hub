from fastapi import APIRouter
import os
from pathlib import Path

from backend.pdf_loader import load_pdf
from backend.chunker import create_chunks
from backend.embeddings import create_embeddings
from backend.qdrant_manager import create_collection
from backend.document_processor import process_document
from backend.indexer import index_documents
from backend.search import search_documents
from backend.generator import generate_answer

router = APIRouter()


@router.get("/")
def home():
    return {
        "message": "Engineering Intelligence Hub Backend Running!"
    }


@router.get("/health")
def health():
    return {
        "status": "Backend Healthy"
    }


@router.get("/read-pdf")
def read_pdf():

    files = os.listdir("documents")

    if not files:
        return {
            "message": "No PDF found"
        }

    file_path = os.path.join(
        "documents",
        files[0]
    )

    pages = load_pdf(file_path)
    chunks = create_chunks(pages)

    return {
        "filename": files[0],
        "total_pages": len(pages),
        "total_chunks": len(chunks)
    }


@router.get("/embeddings")
def embeddings():

    files = os.listdir("documents")

    if not files:
        return {
            "message": "No PDF found"
        }

    file_path = os.path.join(
        "documents",
        files[0]
    )

    pages = load_pdf(file_path)
    chunks = create_chunks(pages)
    vectors = create_embeddings(chunks)

    return {
        "filename": files[0],
        "total_chunks": len(chunks),
        "embedding_dimension": len(vectors[0])
    }


@router.get("/qdrant")
def qdrant():

    client = create_collection()

    return client.get_collections().model_dump()


@router.get("/index")
def index():

    files = os.listdir("documents")

    if not files:
        return {
            "message": "No PDF found"
        }

    total_chunks = 0
    processed_files = []

    for file_name in files:

        file_path = os.path.join(
            "documents",
            file_name
        )

        processed_chunks = process_document(
            file_path
        )

        count = index_documents(
            processed_chunks
        )

        total_chunks += count
        processed_files.append(
            file_name
        )

    return {
        "files_indexed": processed_files,
        "total_chunks": total_chunks
    }


@router.get("/search")
def search(question: str):

    results = search_documents(question)

    response = []

    for point in results:
        response.append(
            point.payload["text"]
        )

    return {
        "question": question,
        "results": response
    }


@router.get("/ask")
def ask(question: str):

    results = search_documents(question)

    answer = generate_answer(
        results,
        question
    )

    sources = []

    for point in results:
        sources.append(
            {
                "document": point.payload["source"],
                "page": point.payload["page"]
            }
        )

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }


# Resolve documents directory relative to this file's parent (project root)
DOCS_DIR = Path(__file__).parent.parent / "documents"


@router.get("/documents")
def list_documents():
    """Return all indexed documents with chunk counts and totals."""

    if not DOCS_DIR.exists():
        return {
            "documents": [],
            "total_docs": 0,
            "total_chunks": 0
        }

    pdf_files = [
        f for f in DOCS_DIR.iterdir()
        if f.suffix.lower() == ".pdf"
    ]

    if not pdf_files:
        return {
            "documents": [],
            "total_docs": 0,
            "total_chunks": 0
        }

    client = create_collection()
    documents = []
    total_chunks = 0

    for pdf_file in pdf_files:
        filename = pdf_file.name

        # Count chunks for this document in Qdrant
        from qdrant_client.models import Filter, FieldCondition, MatchValue

        result = client.count(
            collection_name="engineering_docs",
            count_filter=Filter(
                must=[
                    FieldCondition(
                        key="source",
                        match=MatchValue(value=filename)
                    )
                ]
            ),
            exact=True
        )

        chunk_count = result.count
        total_chunks += chunk_count

        documents.append({
            "name": filename,
            "chunks": chunk_count
        })

    return {
        "documents": documents,
        "total_docs": len(documents),
        "total_chunks": total_chunks
    }