"""Lightweight research workflow primitives."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ResearchQuestion:
    question: str


@dataclass(frozen=True)
class ResearchPlan:
    question: str
    subquestions: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Evidence:
    source_id: str
    text: str
    relevance_score: float


class ResearchPlanner:
    """Creates a simple research plan from a user question."""

    def plan(self, question: ResearchQuestion) -> ResearchPlan:
        return ResearchPlan(
            question=question.question,
            subquestions=[
                f"What evidence directly answers: {question.question}",
                "What are the strongest counterpoints or limitations?",
                "What claims require citation?",
            ],
        )


class EvidenceVerifier:
    """Checks whether enough relevant evidence exists to support synthesis."""

    def has_sufficient_evidence(self, evidence: list[Evidence], threshold: float = 0.7) -> bool:
        return any(item.relevance_score >= threshold for item in evidence)
