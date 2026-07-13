# Build Plan — AI Due Diligence Copilot

## Phase 1 — Ingestion pipeline (Day 1)
- [ ] PDF loader for filings (10-K/10-Q/S-1) with page-level metadata
- [ ] PPTX loader for investor decks (slide-level metadata)
- [ ] CSV/XLSX loader for financial statement exports
- [ ] Chunking strategy: semantic chunking with page/slide/row provenance preserved
- [ ] Per-deal namespace in the vector store

## Phase 2 — Retrieval + Vector Store (Day 1-2)
- [ ] ChromaDB collection per deal
- [ ] Hybrid retrieval (dense + keyword) for numeric/financial terms
- [ ] Metadata filtering (document type, date, section)

## Phase 3 — Analysis pipelines (Day 2-3)
- [ ] Risk assessment pipeline: prompts targeting litigation, debt covenants, customer concentration, regulatory exposure
- [ ] Growth opportunity pipeline: TAM signals, expansion plans, new product lines, management commentary
- [ ] Executive summary pipeline: synthesizes risk + growth + financial health into a one-page brief
- [ ] Citation layer: every generated bullet resolves to `(source_doc, page/slide)`

## Phase 4 — API + CLI (Day 3)
- [ ] FastAPI endpoints: `/ingest`, `/analyze/{mode}`, `/deals/{id}/report`
- [ ] CLI wrapper for local use without running the server

## Phase 5 — Polish (stretch)
- [ ] Financial ratio auto-extraction (debt/equity, current ratio, YoY revenue growth) from statement tables
- [ ] Cross-document contradiction detection (e.g., deck claims vs. filing numbers)
- [ ] Portfolio-level comparison view across multiple deals
- [ ] Simple web UI for report viewing (Streamlit or a small React front end)

## Non-goals (for now)
- Real-time market data ingestion (out of scope — this is a document-analysis tool, not a market-data platform)
- Legal opinion generation — outputs are flagged as analyst-assist only
