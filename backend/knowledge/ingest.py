
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import (
    SentenceTransformerEmbeddingFunction
)


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DOCUMENTS_DIR = PROJECT_ROOT / "backend" / "knowledge" / "documents"
VECTORSTORE_DIR = PROJECT_ROOT / "data" / "vectorstore"

COLLECTION_NAME = "spark_optimization_knowledge"


def split_into_chunks(text, chunk_size=900, overlap=120):
    """
    Split Markdown content into manageable chunks.
    Preserve paragraph boundaries where possible.
    """

    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        if len(paragraph) > chunk_size:

            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            start = 0

            while start < len(paragraph):
                end = start + chunk_size
                chunks.append(paragraph[start:end])
                start += chunk_size - overlap

        elif len(current_chunk) + len(paragraph) + 2 <= chunk_size:

            current_chunk += (
                "\n\n" + paragraph if current_chunk else paragraph
            )

        else:

            chunks.append(current_chunk)
            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def ingest_documents():
    """
    Read Markdown documents, generate embeddings
    and store them in persistent ChromaDB.
    """

    VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)

    embedding_function = SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    client = chromadb.PersistentClient(
        path=str(VECTORSTORE_DIR)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_function,
        metadata={"hnsw:space": "cosine"}
    )

    documents = list(DOCUMENTS_DIR.glob("*.md"))

    if not documents:
        print("No Markdown documents found.")
        return

    total_chunks = 0

    for file_path in documents:

        text = file_path.read_text(encoding="utf-8")
        chunks = split_into_chunks(text)

        # Remove previous chunks for this document
        # so re-ingestion doesn't leave outdated content.
        collection.delete(
            where={"source": file_path.name}
        )

        ids = [
            f"{file_path.stem}_{index}"
            for index in range(len(chunks))
        ]

        metadatas = [
            {
                "source": file_path.name,
                "category": file_path.stem,
                "chunk_index": index
            }
            for index in range(len(chunks))
        ]

        if chunks:
            collection.add(
                ids=ids,
                documents=chunks,
                metadatas=metadatas
            )

        total_chunks += len(chunks)

        print(
            f"Ingested {file_path.name}: "
            f"{len(chunks)} chunks"
        )

    print("\nKnowledge ingestion completed.")
    print(f"Documents processed: {len(documents)}")
    print(f"Total chunks: {total_chunks}")
    print(f"Collection size: {collection.count()}")


if __name__ == "__main__":
    ingest_documents()
