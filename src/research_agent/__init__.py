"""Research Orchestrator Agent — public interface."""

from research_agent.models import (
    Claim,
    CitationEntry,
    Evidence,
    EvidenceScore,
    EvidenceType,
    ResearchPlan,
    ResearchQuestion,
    ResearchReport,
    SourceMetadata,
    SubQuestion,
    VerificationResult,
    VerificationStatus,
    VerificationSummary,
)
from research_agent.planner import ResearchPlanner
from research_agent.retrieval import MockRetriever, RetrieverBase
from research_agent.evidence import EvidenceEvaluator
from research_agent.synthesis import ReportSynthesizer
from research_agent.verification import ClaimExtractor, ClaimVerifier

__all__ = [
    # Models
    "Claim",
    "CitationEntry",
    "Evidence",
    "EvidenceScore",
    "EvidenceType",
    "ResearchPlan",
    "ResearchQuestion",
    "ResearchReport",
    "SourceMetadata",
    "SubQuestion",
    "VerificationResult",
    "VerificationStatus",
    "VerificationSummary",
    # Pipeline components
    "ResearchPlanner",
    "MockRetriever",
    "RetrieverBase",
    "EvidenceEvaluator",
    "ReportSynthesizer",
    "ClaimExtractor",
    "ClaimVerifier",
]
