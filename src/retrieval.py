"""Retrieval logic: turns a natural-language analysis question into
a ranked, citation-ready set of source chunks for a given deal.
"""
from __future__ import annotations

from src.vector_store import VectorStore


def retrieve(deal_id: str, question: str, n_results: int = 8) -> list[dict]:
    """Retrieve the most relevant chunks for a question within one deal's index."""
    store = VectorStore(deal_id)
    return store.query(question, n_results=n_results)


def format_citations(hits: list[dict]) -> str:
    """Render retrieved hits as a citation block to feed into the LLM prompt."""
    lines = []
    for h in hits:
        lines.append(f"[{h['source_file']} — {h['location']}]\n{h['text'][:800]}")
    return "\n\n".join(lines)
