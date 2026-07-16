"""Unit tests for src.ingest — document parsing and chunking."""

import tempfile
import os

from src.ingest import load_pdf, load_pptx, load_directory


class TestLoadPdf:
    def test_load_nonexistent_returns_empty(self):
        result = load_pdf("/nonexistent/file.pdf")
        assert result == []

    def test_load_directory_nonexistent(self):
        result = load_directory("/nonexistent/dir")
        assert result == []


class TestLoadPptx:
    def test_load_nonexistent_returns_empty(self):
        result = load_pptx("/nonexistent/file.pptx")
        assert result == []


class TestLoadDirectory:
    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = load_directory(tmpdir)
            assert result == []

    def test_ignores_unsupported_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with open(os.path.join(tmpdir, "readme.md"), "w") as f:
                f.write("# Test")
            result = load_directory(tmpdir)
            assert result == []
