"""Unit tests for src.vector_store — ChromaDB operations."""

from unittest.mock import MagicMock, patch

from src.vector_store import VectorStore


class TestVectorStore:
    @patch("src.vector_store.chroma.Client")
    def test_initialization(self, mock_client):
        mock_collection = MagicMock()
        mock_client.return_value.get_or_create_collection.return_value = mock_collection
        store = VectorStore("/tmp/test_chroma")
        assert store is not None
