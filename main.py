from contextlib import asynccontextmanager
from functools import lru_cache
import os

import chromadb
from fastapi import FastAPI, HTTPException, Query
from sentence_transformers import SentenceTransformer
from sqlalchemy.exc import SQLAlchemyError

from database import Base, SessionLocal, engine
from models import Knowledge  # Registers the Knowledge table with SQLAlchemy metadata.
from search import search_knowledge

CHROMA_PATH = os.getenv("CHROMA_PATH", "./chroma_db")
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = chroma_client.get_or_create_collection(name="organizational_knowledge")


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Create relational tables when the service starts."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Work Memory Engine",
    description="Keyword and semantic retrieval over imported team knowledge.",
    version="0.2.0",
    lifespan=lifespan,
)


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """Load the embedding model only when semantic search is first requested."""
    return SentenceTransformer("all-MiniLM-L6-v2")


@app.get("/")
def home():
    return {"message": "AI Work Memory Engine", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/search")
def search(query: str = Query(..., min_length=1, max_length=500)):
    """Search relational records using case-insensitive substring matching."""
    try:
        with SessionLocal() as db:
            results = search_knowledge(db, query)
            items = [
                {
                    "source": item.source,
                    "author": item.author,
                    "channel": item.channel,
                    "content": item.content,
                    "timestamp": item.timestamp,
                }
                for item in results
            ]
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="Keyword search is unavailable. Check database connectivity.",
        ) from exc

    return {"query": query, "count": len(items), "results": items}


@app.get("/semantic-search")
def semantic_search(
    query: str = Query(..., min_length=1, max_length=500),
    limit: int = Query(3, ge=1, le=20),
):
    """Retrieve nearest stored documents from the ChromaDB collection."""
    count = collection.count()
    if count == 0:
        return {"query": query, "count": 0, "results": []}

    model = get_embedding_model()
    query_embedding = model.encode(query).tolist()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(limit, count),
        include=["documents", "metadatas", "distances"],
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    items = [
        {"content": document, "metadata": metadata, "distance": distance}
        for document, metadata, distance in zip(documents, metadatas, distances)
    ]
    return {"query": query, "count": len(items), "results": items}
