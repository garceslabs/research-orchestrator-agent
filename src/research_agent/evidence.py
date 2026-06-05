"""Evidence evaluation: scoring retrieved sources on multiple quality dimensions."""

from __future__ import annotations

from datetime import datetime, timezone

from research_agent.models import Evidence, EvidenceScore, EvidenceType


# Credibility baseline by evidence type. Overridden by source-level data when available.
_TYPE_CREDIBILITY: dict[EvidenceType, float] = {
    EvidenceType.ACADEMIC_PAPER: 0.90,
    EvidenceType.PRIMARY_SOURCE: 0.85,
    EvidenceType.TECHNICAL_DOCUMENTATION: 0.80,
    EvidenceType.DATASET: 0.80,
    EvidenceType.SECONDARY_SOURCE: 0.70,
    EvidenceType.EXPERT_OPINION: 0.65,
    EvidenceType.NEWS_ARTICLE: 0.55,
    EvidenceType.UNKNOWN: 0.40,
}


class EvidenceEvaluator:
    """Scores evidence items on five quality dimensions and computes a weighted composite.

    Dimensions
    ----------
    relevance    – keyword overlap between evidence text and the query
    credibility  – trustworthiness of the source type
    freshness    – recency of publication relative to a configurable horizon
    specificity  – presence of concrete, quantitative data
    independence – source-domain diversity relative to the full evidence set
    """

    def __init__(self, freshness_horizon_years: float = 5.0) -> None:
        self._horizon_years = freshness_horizon_years

    def evaluate(
        self,
        evidence: Evidence,
        query: str,
        all_evidence: list[Evidence] | None = None,
    ) -> Evidence:
        """Attach an EvidenceScore to *evidence* and return it (mutates in place)."""
        evidence.score = EvidenceScore(
            relevance=self._relevance(evidence, query),
            credibility=self._credibility(evidence),
            freshness=self._freshness(evidence),
            specificity=self._specificity(evidence),
            independence=self._independence(evidence, all_evidence or []),
        )
        return evidence

    def evaluate_batch(self, evidence_list: list[Evidence], query: str) -> list[Evidence]:
        """Score a collection of evidence items, enabling cross-item independence scoring."""
        return [self.evaluate(ev, query, evidence_list) for ev in evidence_list]

    # ------------------------------------------------------------------
    # Dimension scorers
    # ------------------------------------------------------------------

    @staticmethod
    def _relevance(evidence: Evidence, query: str) -> float:
        """Fraction of query tokens that appear in the evidence text."""
        query_tokens = {t.lower().strip(".,?!") for t in query.split() if len(t) > 2}
        if not query_tokens:
            return 0.5
        text_tokens = {t.lower().strip(".,?!") for t in evidence.text.split()}
        return min(1.0, len(query_tokens & text_tokens) / len(query_tokens))

    @staticmethod
    def _credibility(evidence: Evidence) -> float:
        """Source-type baseline credibility."""
        return _TYPE_CREDIBILITY.get(evidence.source.evidence_type, 0.40)

    def _freshness(self, evidence: Evidence) -> float:
        """Linear decay from 1.0 (published today) to 0.0 (at the horizon)."""
        pub_date = evidence.source.published_date
        if pub_date is None:
            return 0.5  # unknown age — neutral
        now = datetime.now(tz=timezone.utc)
        age_years = (now - pub_date).days / 365.25
        return max(0.0, 1.0 - (age_years / self._horizon_years))

    @staticmethod
    def _specificity(evidence: Evidence) -> float:
        """Proxy for specificity via presence of numeric data and quantitative language."""
        text = evidence.text
        numeric_density = sum(1 for c in text if c.isdigit()) / max(len(text), 1)
        quantitative_hits = sum(
            1 for term in ["%", "percent", " per ", "million", "billion", "thousand"]
            if term in text.lower()
        )
        return min(1.0, numeric_density * 20 + quantitative_hits * 0.1)

    @staticmethod
    def _independence(evidence: Evidence, all_evidence: list[Evidence]) -> float:
        """Penalise sources from over-represented domains in the evidence set."""
        if len(all_evidence) <= 1:
            return 1.0
        domains = [ev.source.domain for ev in all_evidence if ev.source.domain]
        if not domains:
            return 1.0
        same_domain_count = sum(1 for d in domains if d == evidence.source.domain)
        uniqueness = 1.0 - ((same_domain_count - 1) / max(len(domains), 1))
        return max(0.1, min(1.0, uniqueness))
