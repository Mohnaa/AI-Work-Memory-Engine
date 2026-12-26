import os

import chromadb
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
CHROMA_PATH = os.getenv("CHROMA_PATH", "./chroma_db")

DOCUMENTS = [
    "Snowflake ETL migration discussion",
    "Kafka ingestion pipeline architecture",
    "Airflow DAG optimization knowledge-transfer session",
    "Data warehouse scaling discussion",
    "Python backend API implementation",
]


def seed_collection() -> int:
    """Create or update the small demonstration corpus in ChromaDB."""
    model = SentenceTransformer(MODEL_NAME)
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(name="organizational_knowledge")
    embeddings = model.encode(DOCUMENTS).tolist()
    ids = [f"demo-{index}" for index in range(len(DOCUMENTS))]
    collection.upsert(
        ids=ids,
        documents=DOCUMENTS,
        embeddings=embeddings,
        metadatas=[{"source": "demo-seed"} for _ in DOCUMENTS],
    )
    return len(DOCUMENTS)


if __name__ == "__main__":
    print(f"Upserted {seed_collection()} demonstration documents.")
