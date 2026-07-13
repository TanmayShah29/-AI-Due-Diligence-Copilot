"""Structured analysis pipelines: risk, growth, and executive summary.

Each pipeline retrieves a targeted set of chunks for its question set,
then asks the LLM to produce citation-backed bullets rather than free-form prose.
"""
from __future__ import annotations

from src.llm import generate
from src.retrieval import format_citations, retrieve

RISK_QUESTIONS = [
    "litigation, legal proceedings, or regulatory investigations",
    "debt covenants, leverage, and liquidity risk",
    "customer or revenue concentration risk",
    "key person or management turnover risk",
    "competitive threats explicitly named by the company",
]

GROWTH_QUESTIONS = [
    "total addressable market and expansion plans",
    "new product lines or services in development",
    "geographic or channel expansion strategy",
    "management commentary on future growth drivers",
]

PROMPT_TEMPLATE = """You are a due diligence analyst. Using ONLY the source excerpts below,
answer the question with concise, specific bullet points. Every bullet MUST end with
a citation in the exact form [source_file — location] copied from the excerpt it came from.
If the excerpts don't support an answer, say "No supporting evidence found in the provided documents."

Question: {question}

Source excerpts:
{citations}

Answer:"""


def _run_question(deal_id: str, question: str) -> str:
    hits = retrieve(deal_id, question)
    citations = format_citations(hits)
    prompt = PROMPT_TEMPLATE.format(question=question, citations=citations)
    return generate(prompt)


def risk_assessment(deal_id: str) -> dict[str, str]:
    return {q: _run_question(deal_id, q) for q in RISK_QUESTIONS}


def growth_opportunities(deal_id: str) -> dict[str, str]:
    return {q: _run_question(deal_id, q) for q in GROWTH_QUESTIONS}


def executive_summary(deal_id: str) -> str:
    risks = risk_assessment(deal_id)
    growth = growth_opportunities(deal_id)

    synthesis_prompt = f"""You are a due diligence analyst producing a one-page executive summary.
Combine the following risk and growth findings into a tight, cited executive summary
(3-5 sentences on risk, 3-5 sentences on growth, 1-2 sentence overall recommendation).
Preserve all citations exactly as given.

RISK FINDINGS:
{risks}

GROWTH FINDINGS:
{growth}

Executive Summary:"""
    return generate(synthesis_prompt)
