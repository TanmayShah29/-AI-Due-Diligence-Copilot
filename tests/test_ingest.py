"""Basic tests for ingestion chunking."""
from src.ingest import Chunk


def test_chunk_dataclass_holds_provenance():
    c = Chunk(text="Revenue grew 20% YoY", source_file="10-K.pdf", location="page 42", doc_type="filing")
    assert c.source_file == "10-K.pdf"
    assert c.location == "page 42"
    assert c.doc_type == "filing"
