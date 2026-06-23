import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from backend.pdf_loader import load_pdf


def process_document(file_path):

    pages = load_pdf(file_path)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    processed_chunks = []

    chunk_id = 0

    for page_number, page_text in enumerate(
        pages,
        start=1
    ):

        page_chunks = splitter.split_text(
            page_text
        )

        for chunk in page_chunks:

            processed_chunks.append(
                {
                    "chunk_id": chunk_id,
                    "source": os.path.basename(file_path),
                    "page": page_number,
                    "text": chunk
                }
            )

            chunk_id += 1

    return processed_chunks