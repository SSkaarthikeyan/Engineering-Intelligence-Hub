from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes import router
from backend.upload import router as upload_router
from backend.upload_documents import router as upload_documents_router
from backend.delete_document import router as delete_router

app = FastAPI(
    title="Engineering Intelligence Hub",
    description="RAG-based AI knowledge system for engineering documents.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(upload_router)
app.include_router(upload_documents_router)
app.include_router(delete_router)