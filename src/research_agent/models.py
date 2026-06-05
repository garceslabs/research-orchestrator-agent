"""Core data models for the research orchestrator agent."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class EvidenceType(str, Enum):
    PRIMARY_SOURCE = "primary_source"
    SECONDARY_SOURCE = "secondary_source"
    TECHNICAL_DOCUMENTATION = "technical_documentation"
    ACADEMIC_PAPER = "academic_paper"
    NEWS_ARTICLE = "news_article"
    EXPERT_OPINION = "expert_opinion"
    DATASET = "dataset"
    UNKNOWN = "unknown"


class VerificationStatus(str, Enum):
    SUPPORTED = "supported"
    PARTIALLY_SUPPORTED = "partially_supported"
    UNSUPPORTED = "unsupported"
    CONTRADICTED = "contradicted"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


@dataclass(frozen=True)
class ResearchQuestion:
    """A user-provided research question with optional domain hint."""

    question: str
    domain: Optional[str] = None


@dataclass
class SubQuestion:
    """A decomposed sub-question produced by the research planner."""

    question: str
    rationale: str
    required_evidence_types: list[EvidenceType] = field(default_factory=list)
    verification_criteria: list[str] = field(default_factory=list)


@dataclass
class ResearchPlan:
    """Structured plan for answering a research question."""

    question: str
    subquestions: list[SubQuestion] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)
    scope_notes: str = ""


@dataclass(frozen=True)
class SourceMetadata:
    """Provenance metadata for a piece of evidence."""

    source_id: str
    title: str
    url: Optional[str] = None
    author: Optional[str] = None
    published_date: Optional[datetime] = None
    evidence_type: EvidenceType = EvidenceType.UNKNOWN
    domain: Optional[str] = None


@dataclass
class EvidenceScore:
    """Per-dimension quality scores for a single piece of evidence."""

    relevance: float     # 0-1  how directly the evidence answers the query
    credibility: float   # 0-1  trustworthiness of the source
    freshness: float     # 0-1  recency relative to configurable horizon
    specificity: float   # 0-1  precision vs. vagueness (presence of concrete data)
    independence: float  # 0-1  source diversity relative to the rest of the corpus

    @property
    def composite(self) -> float:
        """Weighted composite quality score."""
        return (
            self.relevance * 0.35
            + self.credibility * 0.25
            + self.freshness * 0.15
            + self.specificity * 0.15
            + self.independence * 0.10
        )


@dataclass
class Evidence:
    """A retrieved piece of evidence with source metadata and optional quality score."""

    source_id: str
    text: str
    source: SourceMetadata
    subquestion_index: int = 0
    score: Optional[EvidenceScore] = None

    @property
    def relevance_score(self) -> float:
        """Convenience accessor for the relevance dimension."""
        return self.score.relevance if self.score else 0.0


@dataclass(frozen=True)
class Claim:
    """An atomic factual assertion, extracted from synthesized content."""

    text: str
    source_evidence_ids: tuple[str, ...] = field(default_factory=tuple)
    is_quantitative: bool = False


@dataclass
class VerificationResult:
    """Outcome of verifying a single claim against stored evidence."""

    claim: Claim
    status: VerificationStatus
    supporting_evidence_ids: list[str] = field(default_factory=list)
    confidence: float = 0.0
    notes: str = ""


@dataclass
class CitationEntry:
    """Link between a claim or finding and the source that supports it."""

    claim_text: str
    source_id: str
    source_title: str
    quote: str = ""


@dataclass
class VerificationSummary:
    """Aggregate verification statistics for a research report."""

    total_claims: int
    supported: int
    partially_supported: int
    unsupported: int
    contradicted: int
    results: list[VerificationResult] = field(default_factory=list)

    @property
    def support_rate(self) -> float:
        if self.total_claims == 0:
            return 0.0
        return (self.supported + self.partially_supported * 0.5) / self.total_claims

    @property
    def unsupported_rate(self) -> float:
        if self.total_claims == 0:
            return 0.0
        return (self.unsupported + self.contradicted) / self.total_claims


@dataclass
class ResearchReport:
    """Final structured research output, grounded in retrieved evidence."""

    question: str
    executive_summary: str
    findings: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    citations: list[CitationEntry] = field(default_factory=list)
    verification_summary: Optional[VerificationSummary] = None
    evidence_used: list[Evidence] = field(default_factory=list)
