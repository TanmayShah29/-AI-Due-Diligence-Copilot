"""Smoke test for the AI Due Diligence Copilot.

Verifies each layer independently so a failure tells you exactly which
component broke, instead of one opaque end-to-end error.

Run:
    python -m scripts.smoke_test

Stages:
    1. Config loads
    2. Ingestion dataclass + a synthetic chunk
    3. Vector store: add + query (uses a throwaway temp path, no real docs needed)
    4. Retrieval + citation formatting
    5. LLM call (SKIPPED if no LLM_API_KEY is set — everything else still runs)
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import traceback

PASS = "\033[92mPASS\033[0m"
FAIL = "\033[91mFAIL\033[0m"
SKIP = "\033[93mSKIP\033[0m"

results: list[tuple[str, str, str]] = []  # (stage, status, detail)


def record(stage: str, status: str, detail: str = "") -> None:
    results.append((stage, status, detail))
    print(f"[{status}] {stage}" + (f" — {detail}" if detail else ""))


def main() -> int:
    temp_dir = tempfile.mkdtemp(prefix="ddc_smoke_")

    # ---- Stage 1: Config ----
    try:
        from src.config import config
        record("Config loads", PASS, f"llm_provider={config.llm_provider}")
    except Exception as e:
        record("Config loads", FAIL, str(e))
        traceback.print_exc()
        return 1

    # ---- Stage 2: Ingestion dataclass ----
    try:
        from src.ingest import Chunk

        synthetic_chunks = [
            Chunk(
                text="Acme Corp reported a customer concentration risk: one customer "
                     "represents 42% of total revenue as of FY2025.",
                source_file="10-K-sample.pdf",
                location="page 17",
                doc_type="filing",
            ),
            Chunk(
                text="Management expects the new EMEA expansion to double addressable "
                     "market size within 24 months.",
                source_file="investor-deck-sample.pptx",
                location="slide 9",
                doc_type="deck",
            ),
        ]
        assert synthetic_chunks[0].source_file == "10-K-sample.pdf"
        record("Ingestion Chunk dataclass", PASS, f"{len(synthetic_chunks)} synthetic chunks created")
    except Exception as e:
        record("Ingestion Chunk dataclass", FAIL, str(e))
        traceback.print_exc()
        return 1

    # ---- Stage 3: Vector store add + query ----
    try:
        import src.config as config_module
        config_module.config.vector_store_path = temp_dir  # isolate from real data

        from src.vector_store import VectorStore

        store = VectorStore(deal_id="smoke-test-deal")
        store.add_chunks(synthetic_chunks)
        hits = store.query("customer concentration risk", n_results=2)

        assert len(hits) > 0, "query returned zero hits"
        assert any("concentration" in h["text"].lower() for h in hits), "expected chunk not retrieved"
        record("Vector store add + query", PASS, f"{len(hits)} hit(s) returned, relevant chunk found")
    except Exception as e:
        record("Vector store add + query", FAIL, str(e))
        traceback.print_exc()
        return 1

    # ---- Stage 4: Retrieval + citation formatting ----
    try:
        from src.retrieval import format_citations

        citation_block = format_citations(hits)
        assert "10-K-sample.pdf" in citation_block or "investor-deck-sample.pptx" in citation_block
        record("Retrieval + citation formatting", PASS, "citation block contains source filenames")
    except Exception as e:
        record("Retrieval + citation formatting", FAIL, str(e))
        traceback.print_exc()
        return 1

    # ---- Stage 5: LLM call (optional) ----
    try:
        from src.config import config as cfg

        if not cfg.llm_api_key:
            record("LLM call", SKIP, "no LLM_API_KEY set in .env — skipping live call")
        else:
            from src.llm import generate

            response = generate("Reply with exactly one word: OK")
            assert response.strip(), "LLM returned empty response"
            record("LLM call", PASS, f"got response ({len(response)} chars)")
    except Exception as e:
        record("LLM call", FAIL, str(e))
        traceback.print_exc()

    shutil.rmtree(temp_dir, ignore_errors=True)

    # ---- Summary ----
    print("\n--- Summary ---")
    failed = [r for r in results if r[1] == FAIL]
    for stage, status, detail in results:
        print(f"  {status}  {stage}")

    if failed:
        print(f"\n{len(failed)} stage(s) failed.")
        return 1

    print("\nAll runnable stages passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
