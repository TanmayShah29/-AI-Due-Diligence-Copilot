"""Per-deal vector store management (ChromaDB)."""
from __future__ import annotations

from src.config import config
from src.ingest import Chunk


class VectorStore:
    """Thin wrapper around a ChromaDB collection, one per deal."""

    def __init__(self, deal_id: str):
        import chromadb

        self.deal_id = deal_id
        self._client = chromadb.PersistentClient(path=config.vector_store_path)
        self._collection = self._client.get_or_create_collection(name=f"deal_{deal_id}")

    def add_chunks(self, chunks: list[Chunk]) -> None:
        if not chunks:
            return
        self._collection.add(
            ids=[f"{c.source_file}-{c.location}-{i}" for i, c in enumerate(chunks)],
            documents=[c.text for c in chunks],
            metadatas=[
                {"source_file": c.source_file, "location": c.location, "doc_type": c.doc_type}
                for c in chunks
            ],
        )

    def query(self, query_text: str, n_results: int = 8) -> list[dict]:
        results = self._collection.query(query_texts=[query_text], n_results=n_results)
        hits = []
        for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
            hits.append({"text": doc, **meta})
        return hits
