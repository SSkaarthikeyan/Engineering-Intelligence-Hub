import os
from pathlib import Path

from fastapi import APIRouter, HTTPException
from qdrant_client.models import Filter, FieldCondition, MatchValue

from backend.qdrant_manager import create_collection

router = APIRouter()

# Always resolve documents folder relative to project root
DOCS_DIR = Path(__file__).parent.parent / "documents"


@router.delete("/delete-document/{filename}")
def delete_document(filename: str):

    file_path = DOCS_DIR / filename

    # Delete PDF file
    if file_path.exists():
        file_path.unlink()
    else:
        raise HTTPException(
            status_code=404,
            detail=f"File '{filename}' not found"
        )

    # Delete vectors from Qdrant
    client = create_collection()

    client.delete(
        collection_name="engineering_docs",
        points_selector=Filter(
            must=[
                FieldCondition(
                    key="source",
                    match=MatchValue(value=filename)
                )
            ]
        )
    )

    return {
        "message": f"{filename} deleted successfully"
    }