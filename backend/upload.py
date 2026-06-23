from fastapi import APIRouter, UploadFile, File
from pathlib import Path
import shutil

router = APIRouter()

# Always resolve documents folder relative to project root
DOCS_DIR = Path(__file__).parent.parent / "documents"


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...)
):
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    file_path = DOCS_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "File uploaded successfully",
        "filename": file.filename
    }