"""CLI + FastAPI entrypoint for the AI Due Diligence Copilot."""
from __future__ import annotations

import argparse
import sys

from fastapi import FastAPI

from src.analysis import executive_summary, growth_opportunities, risk_assessment
from src.ingest import load_directory
from src.vector_store import VectorStore

app = FastAPI(title="AI Due Diligence Copilot")


@app.post("/ingest/{deal_id}")
def api_ingest(deal_id: str, path: str):
    chunks = load_directory(path)
    VectorStore(deal_id).add_chunks(chunks)
    return {"deal_id": deal_id, "chunks_ingested": len(chunks)}


@app.get("/analyze/{deal_id}/{mode}")
def api_analyze(deal_id: str, mode: str):
    if mode == "risk":
        return risk_assessment(deal_id)
    if mode == "growth":
        return growth_opportunities(deal_id)
    if mode == "summary":
        return {"summary": executive_summary(deal_id)}
    return {"error": f"unknown mode '{mode}'"}


def _cli() -> None:
    parser = argparse.ArgumentParser(description="AI Due Diligence Copilot CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    ingest_p = sub.add_parser("ingest", help="Ingest a deal's documents")
    ingest_p.add_argument("--deal", required=True)
    ingest_p.add_argument("--path", required=True)

    analyze_p = sub.add_parser("analyze", help="Run an analysis pipeline")
    analyze_p.add_argument("--deal", required=True)
    analyze_p.add_argument("--mode", choices=["risk", "growth", "summary"], required=True)

    args = parser.parse_args()

    if args.command == "ingest":
        chunks = load_directory(args.path)
        VectorStore(args.deal).add_chunks(chunks)
        print(f"Ingested {len(chunks)} chunks for deal '{args.deal}'.")

    elif args.command == "analyze":
        if args.mode == "risk":
            result = risk_assessment(args.deal)
        elif args.mode == "growth":
            result = growth_opportunities(args.deal)
        else:
            result = executive_summary(args.deal)
        print(result)


if __name__ == "__main__":
    sys.exit(_cli() or 0)
