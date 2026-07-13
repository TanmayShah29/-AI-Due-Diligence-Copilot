"""Document ingestion: loaders + chunking for filings, decks, and statements.

Each loader returns a list of Chunk objects that preserve provenance
(source file, page/slide number) so downstream analysis can cite it.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Chunk:
    text: str
    source_file: str
    location: str  # e.g. "page 12", "slide 4", "row 88"
    doc_type: str  # "filing" | "deck" | "statement" | "report"
    metadata: dict = field(default_factory=dict)


def load_pdf(path: str, doc_type: str = "filing") -> list[Chunk]:
    """Load a PDF filing/report, chunked per page."""
    from pypdf import PdfReader

    reader = PdfReader(path)
    chunks: list[Chunk] = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            chunks.append(
                Chunk(text=text, source_file=os.path.basename(path),
                      location=f"page {i}", doc_type=doc_type)
            )
    return chunks


def load_pptx(path: str) -> list[Chunk]:
    """Load an investor presentation, chunked per slide."""
    from pptx import Presentation

    prs = Presentation(path)
    chunks: list[Chunk] = []
    for i, slide in enumerate(prs.slides, start=1):
        texts = [
            shape.text for shape in slide.shapes
            if getattr(shape, "has_text_frame", False) and shape.text.strip()
        ]
        if texts:
            chunks.append(
                Chunk(text="\n".join(texts), source_file=os.path.basename(path),
                      location=f"slide {i}", doc_type="deck")
            )
    return chunks


def load_spreadsheet(path: str) -> list[Chunk]:
    """Load a financial statement export (CSV/XLSX), chunked per sheet/row block."""
    import pandas as pd

    chunks: list[Chunk] = []
    xls = pd.ExcelFile(path) if path.endswith((".xlsx", ".xls")) else None
    sheets = {"Sheet1": pd.read_csv(path)} if xls is None else {
        name: xls.parse(name) for name in xls.sheet_names
    }
    for sheet_name, df in sheets.items():
        text = df.to_string(index=False)
        chunks.append(
            Chunk(text=text, source_file=os.path.basename(path),
                  location=f"sheet '{sheet_name}'", doc_type="statement")
        )
    return chunks


def load_directory(path: str) -> list[Chunk]:
    """Load every supported file in a deal's document folder."""
    chunks: list[Chunk] = []
    for file in Path(path).glob("**/*"):
        if file.suffix.lower() == ".pdf":
            chunks.extend(load_pdf(str(file)))
        elif file.suffix.lower() == ".pptx":
            chunks.extend(load_pptx(str(file)))
        elif file.suffix.lower() in (".csv", ".xlsx", ".xls"):
            chunks.extend(load_spreadsheet(str(file)))
    return chunks
