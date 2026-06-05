"""Claim-level verification: check whether synthesized claims are supported by evidence."""

from __future__ import annotations

from research_agent.models import (
    Claim,
    Evidence,
    ResearchReport,
    VerificationResult,
    VerificationStatus,
    VerificationSummary,
)


class ClaimExtractor:
    """Extracts atomic claims from free text.

    Production version would use a structured-output LLM. This implementation
    splits on sentence boundaries as a lightweight, deterministic proxy.
    """

    _MIN_CLAIM_LENGTH = 20

    def extract(self, text: str) -> list[Claim]:
        """Return a list of Claim objects from *text*."""
        sentences = [
            s.strip()
            for s in text.replace("\n", " ").split(".")
            if len(s.strip()) >= self._MIN_CLAIM_LENGTH
        ]
        return [
            Claim(text=s, is_quantitative=self._is_quantitative(s))
            for s in sentences
        ]

    @staticmethod
    def _is_quantitative(text: str) -> bool:
        quantitative_markers = ["%", "percent", " per ", "million", "billion", "ratio", "rate"]
        return any(m in text.lower() for m in quantitative_markers) or any(c.isdigit() for c in text)


class ClaimVerifier:
    """Checks whether claims are supported by stored evidence using keyword overlap.

    A production system would use semantic similarity or an LLM-as-judge approach.
    The keyword approach here is deterministic and requires no external calls.

    Thresholds
    ----------
    STRONG_SUPPORT  – overlap ≥ 0.40 → SUPPORTED
    PARTIAL_SUPPORT – overlap ≥ 0.15 → PARTIALLY_SUPPORTED
    below both      → UNSUPPORTED
    """

    STRONG_SUPPORT_THRESHOLD: float = 0.40
    PARTIAL_SUPPORT_THRESHOLD: float = 0.15

    def verify(self, claim: Claim, evidence: list[Evidence]) -> VerificationResult:
        """Verify *claim* against *evidence* and return a VerificationResult."""
        claim_tokens = self._tokenize(claim.text)
        best_overlap = 0.0
        supporting_ids: list[str] = []

        for ev in evidence:
            overlap = self._overlap(claim_tokens, self._tokenize(ev.text))
            if overlap >= self.PARTIAL_SUPPORT_THRESHOLD:
                supporting_ids.append(ev.source_id)
                best_overlap = max(best_overlap, overlap)

        status, confidence = self._classify(best_overlap, supporting_ids)
        return VerificationResult(
            claim=claim,
            status=status,
            supporting_evidence_ids=supporting_ids,
            confidence=round(confidence, 4),
            notes=self._notes(status, supporting_ids),
        )

    def verify_report(self, report: ResearchReport) -> VerificationSummary:
        """Extract and verify all claims in the report's summary and findings."""
        extractor = ClaimExtractor()
        all_text = report.executive_summary + " " + " ".join(report.findings)
        claims = extractor.extract(all_text)

        results = [self.verify(claim, report.evidence_used) for claim in claims]

        counts: dict[VerificationStatus, int] = {s: 0 for s in VerificationStatus}
        for r in results:
            counts[r.status] += 1

        return VerificationSummary(
            total_claims=len(results),
            supported=counts[VerificationStatus.SUPPORTED],
            partially_supported=counts[VerificationStatus.PARTIALLY_SUPPORTED],
            unsupported=counts[VerificationStatus.UNSUPPORTED],
            contradicted=counts[VerificationStatus.CONTRADICTED],
            results=results,
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        return {t.lower().strip(".,?!()[]\"'") for t in text.split() if len(t) > 3}

    @staticmethod
    def _overlap(a: set[str], b: set[str]) -> float:
        if not a or not b:
            return 0.0
        return len(a & b) / min(len(a), len(b))

    def _classify(
        self, best_overlap: float, supporting_ids: list[str]
    ) -> tuple[VerificationStatus, float]:
        if best_overlap >= self.STRONG_SUPPORT_THRESHOLD:
            return VerificationStatus.SUPPORTED, min(1.0, best_overlap)
        if best_overlap >= self.PARTIAL_SUPPORT_THRESHOLD or supporting_ids:
            return VerificationStatus.PARTIALLY_SUPPORTED, best_overlap
        return VerificationStatus.UNSUPPORTED, 0.0

    @staticmethod
    def _notes(status: VerificationStatus, supporting_ids: list[str]) -> str:
        if status == VerificationStatus.SUPPORTED:
            return f"Supported by {len(supporting_ids)} evidence item(s)."
        if status == VerificationStatus.PARTIALLY_SUPPORTED:
            return f"Weak or indirect support from {len(supporting_ids)} source(s)."
        return "No matching evidence found. Claim may require additional sourcing."
