
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import (
    SentenceTransformerEmbeddingFunction
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

VECTORSTORE_DIR = PROJECT_ROOT / "data" / "vectorstore"

COLLECTION_NAME = "spark_optimization_knowledge"


def get_knowledge_collection():
    """
    Connect to the existing persistent ChromaDB collection.
    """

    embedding_function = SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    client = chromadb.PersistentClient(
        path=str(VECTORSTORE_DIR)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_function
    )

    return collection


def search_knowledge(query, n_results=3, category=None):
    """
    Search Spark optimization knowledge using semantic retrieval.
    """

    collection = get_knowledge_collection()

    total_documents = collection.count()

    if total_documents == 0:
        return []

    search_options = {
        "query_texts": [query],
        "n_results": min(n_results, total_documents)
    }

    if category:
        search_options["where"] = {
            "category": category
        }

    results = collection.query(**search_options)

    retrieved_documents = []

    for index in range(len(results["documents"][0])):

        retrieved_documents.append({
            "content": results["documents"][0][index],
            "source": results["metadatas"][0][index]["source"],
            "category": results["metadatas"][0][index]["category"],
            "distance": results["distances"][0][index]
        })

    return retrieved_documents
