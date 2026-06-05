"""Retrieval abstractions for research evidence.

The production retrieval layer connects to search APIs, vector stores, or
document corpora. This module ships a deterministic mock corpus so the full
pipeline runs and is testable without any external dependencies.
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone

from research_agent.models import Evidence, EvidenceType, SourceMetadata


class RetrieverBase(ABC):
    """Abstract base for all retrieval backends."""

    @abstractmethod
    def retrieve(self, query: str, top_k: int = 5) -> list[Evidence]:
        """Return up to *top_k* evidence items relevant to *query*."""


@dataclass(frozen=True)
class _CorpusDoc:
    """Internal representation of a mock-corpus document."""

    doc_id: str
    title: str
    text: str
    keywords: list[str]
    evidence_type: EvidenceType
    published_date: datetime
    domain: str
    credibility: float  # pre-assigned 0-1, used in credibility scoring


_MOCK_CORPUS: list[_CorpusDoc] = [
    _CorpusDoc(
        doc_id="arxiv-2301-001",
        title="Evaluating Reliability of Large Language Model Agents",
        text=(
            "LLM-based agents exhibit high variance in reliability across task types. "
            "Structured planning and tool-use significantly reduce failure rates. "
            "Chain-of-thought prompting improves reasoning accuracy by 18% on average across benchmarks."
        ),
        keywords=["llm", "agent", "reliability", "planning", "tool", "chain-of-thought", "accuracy"],
        evidence_type=EvidenceType.ACADEMIC_PAPER,
        published_date=datetime(2023, 1, 15, tzinfo=timezone.utc),
        domain="technical",
        credibility=0.90,
    ),
    _CorpusDoc(
        doc_id="arxiv-2307-002",
        title="RAG: Retrieval-Augmented Generation for Knowledge-Intensive NLP",
        text=(
            "Retrieval-augmented generation outperforms parametric-only models on "
            "knowledge-intensive tasks by grounding outputs in retrieved documents. "
            "Evidence grounding reduces hallucination rates by approximately 30%."
        ),
        keywords=["rag", "retrieval", "generation", "grounding", "hallucination", "knowledge", "documents"],
        evidence_type=EvidenceType.ACADEMIC_PAPER,
        published_date=datetime(2023, 7, 5, tzinfo=timezone.utc),
        domain="technical",
        credibility=0.92,
    ),
    _CorpusDoc(
        doc_id="blog-2024-003",
        title="Production Lessons from Deploying LLM Research Agents",
        text=(
            "Teams deploying LLM research agents report that citation tracking and "
            "source attribution are among the hardest engineering problems. "
            "Without structured verification, unsupported claims appear in roughly 40% of outputs."
        ),
        keywords=["production", "deployment", "llm", "agent", "citation", "verification", "source", "attribution"],
        evidence_type=EvidenceType.EXPERT_OPINION,
        published_date=datetime(2024, 2, 10, tzinfo=timezone.utc),
        domain="technical",
        credibility=0.72,
    ),
    _CorpusDoc(
        doc_id="docs-2023-004",
        title="LangChain Agent Documentation: Tool Use and Planning",
        text=(
            "LangChain's agent framework exposes a ReAct-style planning loop that alternates "
            "between reasoning and action. Tool selection is a key reliability bottleneck."
        ),
        keywords=["langchain", "agent", "tool", "planning", "react", "framework", "reasoning"],
        evidence_type=EvidenceType.TECHNICAL_DOCUMENTATION,
        published_date=datetime(2023, 6, 1, tzinfo=timezone.utc),
        domain="technical",
        credibility=0.80,
    ),
    _CorpusDoc(
        doc_id="arxiv-2310-005",
        title="Factuality and Hallucination in LLM-Generated Research Summaries",
        text=(
            "Systematic evaluation shows that LLMs hallucinate at least one factual error in "
            "27% of research summary paragraphs. Grounding with retrieved evidence reduces "
            "this to under 8% when verification is applied."
        ),
        keywords=["factuality", "hallucination", "llm", "research", "summary", "verification", "grounding", "error"],
        evidence_type=EvidenceType.ACADEMIC_PAPER,
        published_date=datetime(2023, 10, 20, tzinfo=timezone.utc),
        domain="technical",
        credibility=0.88,
    ),
    _CorpusDoc(
        doc_id="news-2024-006",
        title="AI Research Tools Are Replacing Traditional Literature Reviews",
        text=(
            "Enterprise adoption of AI research agents grew 65% in 2023. "
            "Companies cite speed and coverage as primary benefits, but accuracy concerns persist."
        ),
        keywords=["enterprise", "adoption", "ai", "research", "tool", "literature", "review", "accuracy"],
        evidence_type=EvidenceType.NEWS_ARTICLE,
        published_date=datetime(2024, 1, 8, tzinfo=timezone.utc),
        domain="market",
        credibility=0.65,
    ),
    _CorpusDoc(
        doc_id="arxiv-2308-007",
        title="Chain-of-Thought Prompting Elicits Reasoning in Large Language Models",
        text=(
            "Chain-of-thought (CoT) prompting substantially improves multi-step reasoning. "
            "Performance gains are most pronounced on tasks requiring arithmetic, symbolic, "
            "and common-sense reasoning."
        ),
        keywords=["chain-of-thought", "cot", "reasoning", "prompting", "llm", "arithmetic", "symbolic"],
        evidence_type=EvidenceType.ACADEMIC_PAPER,
        published_date=datetime(2023, 8, 14, tzinfo=timezone.utc),
        domain="technical",
        credibility=0.93,
    ),
    _CorpusDoc(
        doc_id="report-2024-008",
        title="State of AI: Evidence Quality in Automated Research Systems",
        text=(
            "Independent review panels found that automated research systems frequently "
            "over-cite low-quality sources. Credibility scoring and source independence "
            "checks are underimplemented across current tools."
        ),
        keywords=["evidence", "quality", "source", "credibility", "independence", "review", "automated", "scoring"],
        evidence_type=EvidenceType.PRIMARY_SOURCE,
        published_date=datetime(2024, 3, 1, tzinfo=timezone.utc),
        domain="technical",
        credibility=0.85,
    ),
]


class MockRetriever(RetrieverBase):
    """Deterministic in-memory retriever using keyword-overlap scoring.

    Suitable for local development, testing, and portfolio demonstrations
    without any external API access.
    """

    def __init__(self, corpus: list[_CorpusDoc] | None = None) -> None:
        self._corpus = corpus if corpus is not None else _MOCK_CORPUS

    def retrieve(self, query: str, top_k: int = 5) -> list[Evidence]:
        """Return up to *top_k* evidence items ranked by keyword overlap."""
        query_tokens = self._tokenize(query)
        scored: list[tuple[float, _CorpusDoc]] = []

        for doc in self._corpus:
            score = self._keyword_overlap(query_tokens, set(doc.keywords))
            if score > 0.0:
                scored.append((score, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [self._to_evidence(doc) for _, doc in scored[:top_k]]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        return {t.lower().strip(".,?!") for t in text.split() if len(t) > 2}

    @staticmethod
    def _keyword_overlap(query_tokens: set[str], doc_keywords: set[str]) -> float:
        if not query_tokens or not doc_keywords:
            return 0.0
        matches = query_tokens & doc_keywords
        return len(matches) / math.sqrt(len(query_tokens) * len(doc_keywords))

    @staticmethod
    def _to_evidence(doc: _CorpusDoc) -> Evidence:
        source = SourceMetadata(
            source_id=doc.doc_id,
            title=doc.title,
            evidence_type=doc.evidence_type,
            published_date=doc.published_date,
            domain=doc.domain,
        )
        return Evidence(source_id=doc.doc_id, text=doc.text, source=source)
