from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_chunks(pages):
    text = "\n".join(pages)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = splitter.split_text(text)

    return chunks