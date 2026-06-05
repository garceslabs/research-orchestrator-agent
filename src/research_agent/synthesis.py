"""Citation-aware research report synthesis."""

from __future__ import annotations

from research_agent.models import (
    CitationEntry,
    Evidence,
    ResearchPlan,
    ResearchReport,
)


class ReportSynthesizer:
    """Assembles a structured ResearchReport from a plan and a set of scored evidence.

    In production this calls a structured-output LLM. The template-based
    implementation here keeps the full pipeline runnable and testable without
    any LLM dependency, while preserving the same interface.
    """

    # Evidence items below this composite threshold are excluded from findings.
    MIN_COMPOSITE = 0.30

    def synthesize(self, plan: ResearchPlan, evidence: list[Evidence]) -> ResearchReport:
        """Build and return a ResearchReport."""
        usable = [ev for ev in evidence if ev.score and ev.score.composite >= self.MIN_COMPOSITE]
        findings = self._build_findings(plan, usable)
        citations = self._build_citations(usable)
        limitations = self._build_limitations(plan, usable)

        return ResearchReport(
            question=plan.question,
            executive_summary=self._executive_summary(plan, usable, findings),
            findings=findings,
            limitations=limitations,
            citations=citations,
            evidence_used=usable,
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _build_findings(self, plan: ResearchPlan, evidence: list[Evidence]) -> list[str]:
        findings: list[str] = []

        for i, subq in enumerate(plan.subquestions):
            subq_evidence = [ev for ev in evidence if ev.subquestion_index == i]
            if not subq_evidence:
                continue
            best = max(subq_evidence, key=lambda ev: ev.score.composite if ev.score else 0.0)
            excerpt = best.text if len(best.text) <= 200 else best.text[:200] + "..."
            findings.append(f"[{subq.question}] — {best.source.title}: {excerpt}")

        # Fall back to top evidence overall when subquestion attribution is absent.
        if not findings and evidence:
            ranked = sorted(evidence, key=lambda ev: ev.score.composite if ev.score else 0.0, reverse=True)
            for ev in ranked[:3]:
                findings.append(f"[General finding] — {ev.source.title}: {ev.text[:200]}")

        return findings

    @staticmethod
    def _build_citations(evidence: list[Evidence]) -> list[CitationEntry]:
        seen: set[str] = set()
        citations: list[CitationEntry] = []
        for ev in evidence:
            if ev.source_id not in seen:
                seen.add(ev.source_id)
                claim_text = ev.text[:80] + "..." if len(ev.text) > 80 else ev.text
                citations.append(CitationEntry(
                    claim_text=claim_text,
                    source_id=ev.source_id,
                    source_title=ev.source.title,
                    quote=ev.text[:120],
                ))
        return citations

    @staticmethod
    def _build_limitations(plan: ResearchPlan, evidence: list[Evidence]) -> list[str]:
        limitations: list[str] = []

        covered = {ev.subquestion_index for ev in evidence}
        uncovered_indices = [i for i in range(len(plan.subquestions)) if i not in covered]
        if uncovered_indices:
            labels = ", ".join(
                '"' + plan.subquestions[i].question[:55] + '..."' for i in uncovered_indices
            )
            limitations.append(f"No evidence found for {len(uncovered_indices)} subquestion(s): {labels}")

        low_credibility = [ev for ev in evidence if ev.score and ev.score.credibility < 0.65]
        if low_credibility:
            limitations.append(
                f"{len(low_credibility)} evidence item(s) fall below the credibility threshold."
            )

        if len(evidence) < 3:
            limitations.append("Fewer than 3 evidence items were used; conclusions may lack breadth.")

        return limitations

    @staticmethod
    def _executive_summary(
        plan: ResearchPlan, evidence: list[Evidence], findings: list[str]
    ) -> str:
        n_sources = len({ev.source_id for ev in evidence})
        return (
            f"Research into '{plan.question}' produced {len(findings)} finding(s) "
            f"grounded in {n_sources} source(s). "
            "Findings are tied to retrieved evidence; see Citations for traceability. "
            "Consult the Limitations section for coverage gaps and low-credibility sources."
        )
