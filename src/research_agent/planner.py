"""Research planning: converts a question into a structured research plan."""

from __future__ import annotations

from research_agent.models import (
    EvidenceType,
    ResearchPlan,
    ResearchQuestion,
    SubQuestion,
)


class ResearchPlanner:
    """Decomposes a research question into a structured, five-part research plan.

    Uses rule-based decomposition for determinism and testability. A production
    version would delegate to a planning LLM with structured output, keeping
    this same interface.
    """

    _DOMAIN_EVIDENCE_HINTS: dict[str, list[EvidenceType]] = {
        "technical": [EvidenceType.TECHNICAL_DOCUMENTATION, EvidenceType.ACADEMIC_PAPER],
        "science": [EvidenceType.ACADEMIC_PAPER, EvidenceType.DATASET],
        "market": [EvidenceType.NEWS_ARTICLE, EvidenceType.EXPERT_OPINION],
        "policy": [EvidenceType.PRIMARY_SOURCE, EvidenceType.NEWS_ARTICLE],
        "history": [EvidenceType.PRIMARY_SOURCE, EvidenceType.SECONDARY_SOURCE],
    }

    def plan(self, question: ResearchQuestion) -> ResearchPlan:
        """Return a ResearchPlan with 5 subquestions for the given question."""
        return ResearchPlan(
            question=question.question,
            subquestions=self._decompose(question),
            assumptions=self._infer_assumptions(question),
            scope_notes=self._scope_note(question),
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _decompose(self, question: ResearchQuestion) -> list[SubQuestion]:
        q = question.question
        domain_types = self._domain_evidence_types(question.domain or "")

        return [
            SubQuestion(
                question=f"What is the current state of knowledge on: {q}",
                rationale="Establish the factual baseline before examining nuances.",
                required_evidence_types=domain_types,
                verification_criteria=[
                    "At least two independent sources agree on the baseline.",
                    "Sources are from the relevant time period.",
                ],
            ),
            SubQuestion(
                question=f"What are the strongest arguments or evidence supporting: {q}",
                rationale="Surface pro evidence to ensure balanced synthesis.",
                required_evidence_types=[EvidenceType.PRIMARY_SOURCE, *domain_types],
                verification_criteria=[
                    "Claims are backed by primary or peer-reviewed sources.",
                    "Quantitative data is present where applicable.",
                ],
            ),
            SubQuestion(
                question=f"What are the known limitations, counterarguments, or contradictions regarding: {q}",
                rationale="Identify conflicting evidence to avoid one-sided synthesis.",
                required_evidence_types=[EvidenceType.ACADEMIC_PAPER, EvidenceType.EXPERT_OPINION],
                verification_criteria=[
                    "At least one dissenting or cautionary source is cited.",
                    "Limitations are specific, not generic.",
                ],
            ),
            SubQuestion(
                question=f"What key claims in answering '{q}' require direct citation support?",
                rationale="Identify high-stakes assertions to ensure citation coverage.",
                required_evidence_types=domain_types,
                verification_criteria=[
                    "Every quantitative claim has a source.",
                    "No unsupported generalizations remain.",
                ],
            ),
            SubQuestion(
                question=f"What gaps or uncertainties remain after reviewing available evidence for: {q}",
                rationale="Surface honest uncertainty rather than synthesizing beyond the evidence.",
                required_evidence_types=[EvidenceType.EXPERT_OPINION, EvidenceType.ACADEMIC_PAPER],
                verification_criteria=[
                    "Gaps are explicitly named, not ignored.",
                    "Confidence levels are calibrated to evidence quality.",
                ],
            ),
        ]

    def _domain_evidence_types(self, domain: str) -> list[EvidenceType]:
        domain_lower = domain.lower()
        for key, types in self._DOMAIN_EVIDENCE_HINTS.items():
            if key in domain_lower:
                return list(types)
        return [EvidenceType.PRIMARY_SOURCE, EvidenceType.SECONDARY_SOURCE]

    def _infer_assumptions(self, question: ResearchQuestion) -> list[str]:
        return [
            "The question is researchable using publicly available sources.",
            "Evidence published within the last 5 years is considered current unless domain context suggests otherwise.",
            "Primary and peer-reviewed sources are treated as more credible than opinion pieces.",
        ]

    def _scope_note(self, question: ResearchQuestion) -> str:
        domain_suffix = f" in the {question.domain} domain" if question.domain else ""
        return (
            f"Research is scoped to answering: '{question.question}'{domain_suffix}. "
            "Only evidence directly relevant to the question or its subquestions will be included."
        )
