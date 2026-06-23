from fastapi import APIRouter, UploadFile, File
from typing import List
from pathlib import Path
import shutil

from backend.document_processor import process_document
from backend.indexer import index_documents

router = APIRouter()

# Always resolve documents folder relative to project root
DOCS_DIR = Path(__file__).parent.parent / "documents"


@router.post("/upload-documents")
async def upload_documents(
    files: List[UploadFile] = File(...)
):
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    uploaded_files = []
    total_chunks = 0

    for file in files:

        file_path = DOCS_DIR / file.filename

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        processed_chunks = process_document(str(file_path))

        count = index_documents(processed_chunks)

        total_chunks += count
        uploaded_files.append(file.filename)

    return {
        "files_uploaded": uploaded_files,
        "total_chunks_indexed": total_chunks
    }