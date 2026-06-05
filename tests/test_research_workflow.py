"""Deterministic tests for the research orchestrator pipeline."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from research_agent.evidence import EvidenceEvaluator
from research_agent.models import (
    Claim,
    Evidence,
    EvidenceScore,
    EvidenceType,
    ResearchPlan,
    ResearchQuestion,
    ResearchReport,
    SourceMetadata,
    SubQuestion,
    VerificationStatus,
)
from research_agent.planner import ResearchPlanner
from research_agent.retrieval import MockRetriever
from research_agent.synthesis import ReportSynthesizer
from research_agent.verification import ClaimExtractor, ClaimVerifier


# ---------------------------------------------------------------------------
# Shared test helpers
# ---------------------------------------------------------------------------


def _source(
    source_id: str = "src-1",
    title: str = "Test Source",
    evidence_type: EvidenceType = EvidenceType.ACADEMIC_PAPER,
    published_date: datetime | None = None,
    domain: str = "technical",
) -> SourceMetadata:
    return SourceMetadata(
        source_id=source_id,
        title=title,
        evidence_type=evidence_type,
        published_date=published_date or datetime(2023, 6, 1, tzinfo=timezone.utc),
        domain=domain,
    )


def _evidence(
    source_id: str = "src-1",
    text: str = "LLM agents show 18% improvement in accuracy with chain-of-thought prompting.",
    score: EvidenceScore | None = None,
    subquestion_index: int = 0,
) -> Evidence:
    ev = Evidence(source_id=source_id, text=text, source=_source(source_id=source_id))
    ev.subquestion_index = subquestion_index
    if score is not None:
        ev.score = score
    return ev


def _good_score() -> EvidenceScore:
    return EvidenceScore(relevance=0.85, credibility=0.90, freshness=0.80, specificity=0.70, independence=0.90)


def _plan(question: str = "How reliable are LLM agents?") -> ResearchPlan:
    return ResearchPlan(
        question=question,
        subquestions=[
            SubQuestion(
                question="What is the current reliability of LLM agents?",
                rationale="Establish baseline",
                required_evidence_types=[EvidenceType.ACADEMIC_PAPER],
                verification_criteria=["Two independent sources agree."],
            ),
        ],
        assumptions=["Sources are from the last 5 years."],
    )


# ---------------------------------------------------------------------------
# Planner
# ---------------------------------------------------------------------------


class TestResearchPlanner:

    def test_produces_five_subquestions(self):
        plan = ResearchPlanner().plan(ResearchQuestion("How reliable are LLM agents?"))
        assert len(plan.subquestions) == 5

    def test_preserves_question_text(self):
        q = "What makes AI research agents trustworthy?"
        plan = ResearchPlanner().plan(ResearchQuestion(q))
        assert plan.question == q

    def test_each_subquestion_has_evidence_types(self):
        plan = ResearchPlanner().plan(ResearchQuestion("What are RAG limitations?"))
        for subq in plan.subquestions:
            assert isinstance(subq.required_evidence_types, list)
            assert len(subq.required_evidence_types) >= 1

    def test_each_subquestion_has_verification_criteria(self):
        plan = ResearchPlanner().plan(ResearchQuestion("How do agents handle uncertainty?"))
        for subq in plan.subquestions:
            assert len(subq.verification_criteria) >= 1

    def test_plan_includes_assumptions(self):
        plan = ResearchPlanner().plan(ResearchQuestion("What is the best RAG architecture?"))
        assert len(plan.assumptions) >= 1

    def test_technical_domain_suggests_academic_evidence(self):
        plan = ResearchPlanner().plan(ResearchQuestion("ML best practices?", domain="technical"))
        all_types = [t for sq in plan.subquestions for t in sq.required_evidence_types]
        technical = {EvidenceType.ACADEMIC_PAPER, EvidenceType.TECHNICAL_DOCUMENTATION}
        assert any(t in technical for t in all_types)

    def test_scope_note_is_present(self):
        plan = ResearchPlanner().plan(ResearchQuestion("Is GPT-4 safe?"))
        assert len(plan.scope_notes) > 0

    def test_subquestions_reference_original_question(self):
        q = "How do multi-hop agents reason?"
        plan = ResearchPlanner().plan(ResearchQuestion(q))
        combined = " ".join(sq.question for sq in plan.subquestions)
        assert q in combined or "multi-hop" in combined or "agents" in combined


# ---------------------------------------------------------------------------
# Retrieval
# ---------------------------------------------------------------------------


class TestMockRetriever:

    def test_returns_results_for_known_topic(self):
        results = MockRetriever().retrieve("LLM agent reliability", top_k=3)
        assert len(results) > 0

    def test_respects_top_k(self):
        results = MockRetriever().retrieve("agent planning tool reasoning", top_k=2)
        assert len(results) <= 2

    def test_results_are_evidence_instances(self):
        for ev in MockRetriever().retrieve("hallucination grounding retrieval"):
            assert isinstance(ev, Evidence)
            assert ev.source_id
            assert ev.text

    def test_unrelated_query_returns_empty(self):
        results = MockRetriever().retrieve("xyzzy gobbledygook foobar baz")
        assert len(results) == 0

    def test_source_metadata_is_populated(self):
        for ev in MockRetriever().retrieve("LLM hallucination verification"):
            assert ev.source.title
            assert ev.source.evidence_type in EvidenceType.__members__.values()

    def test_scores_not_pre_assigned(self):
        # Scoring is the responsibility of EvidenceEvaluator, not the retriever.
        for ev in MockRetriever().retrieve("agent reliability"):
            assert ev.score is None


# ---------------------------------------------------------------------------
# Evidence evaluation
# ---------------------------------------------------------------------------


class TestEvidenceEvaluator:

    def test_evaluate_attaches_score(self):
        ev = _evidence(text="LLM agents improve accuracy with chain-of-thought prompting.")
        EvidenceEvaluator().evaluate(ev, query="LLM agent accuracy prompting")
        assert ev.score is not None

    def test_composite_score_in_range(self):
        ev = _evidence()
        EvidenceEvaluator().evaluate(ev, query="LLM agent reliability")
        assert 0.0 <= ev.score.composite <= 1.0

    def test_matching_query_scores_higher_relevance(self):
        evaluator = EvidenceEvaluator()
        ev_match = _evidence(text="LLM reliability agent verification accuracy improvement")
        ev_other = _evidence(text="Climate change affects global temperature patterns")
        evaluator.evaluate(ev_match, query="LLM agent reliability")
        evaluator.evaluate(ev_other, query="LLM agent reliability")
        assert ev_match.score.relevance > ev_other.score.relevance

    def test_academic_paper_more_credible_than_news(self):
        evaluator = EvidenceEvaluator()
        academic = Evidence(source_id="a", text="text", source=_source(evidence_type=EvidenceType.ACADEMIC_PAPER))
        news = Evidence(source_id="b", text="text", source=_source(evidence_type=EvidenceType.NEWS_ARTICLE))
        evaluator.evaluate(academic, query="topic")
        evaluator.evaluate(news, query="topic")
        assert academic.score.credibility > news.score.credibility

    def test_recent_evidence_fresher_than_old(self):
        evaluator = EvidenceEvaluator(freshness_horizon_years=5.0)
        recent = Evidence(source_id="r", text="t", source=_source(published_date=datetime(2024, 1, 1, tzinfo=timezone.utc)))
        old = Evidence(source_id="o", text="t", source=_source(published_date=datetime(2010, 1, 1, tzinfo=timezone.utc)))
        evaluator.evaluate(recent, query="topic")
        evaluator.evaluate(old, query="topic")
        assert recent.score.freshness > old.score.freshness

    def test_numeric_evidence_more_specific(self):
        evaluator = EvidenceEvaluator()
        specific = _evidence(text="Accuracy improved by 18.3% on the benchmark suite.")
        vague = _evidence(text="Performance improved significantly in some cases.")
        evaluator.evaluate(specific, query="accuracy")
        evaluator.evaluate(vague, query="accuracy")
        assert specific.score.specificity > vague.score.specificity

    def test_batch_scores_all_items(self):
        batch = [_evidence(f"src-{i}", text=f"Evidence about LLM agents {i}") for i in range(4)]
        EvidenceEvaluator().evaluate_batch(batch, "LLM agents")
        assert all(ev.score is not None for ev in batch)

    def test_same_domain_lowers_independence(self):
        sources = [
            Evidence(source_id=f"t{i}", text="technical text", source=_source(source_id=f"t{i}", domain="technical"))
            for i in range(5)
        ]
        EvidenceEvaluator().evaluate_batch(sources, query="topic")
        assert sources[0].score.independence < 0.9

    def test_unknown_publication_date_gives_neutral_freshness(self):
        src = SourceMetadata(source_id="x", title="Unknown", published_date=None, evidence_type=EvidenceType.UNKNOWN)
        ev = Evidence(source_id="x", text="some text", source=src)
        EvidenceEvaluator().evaluate(ev, query="topic")
        assert ev.score.freshness == 0.5


# ---------------------------------------------------------------------------
# Synthesis
# ---------------------------------------------------------------------------


class TestReportSynthesizer:

    def _scored_evidence(self) -> list[Evidence]:
        ev = _evidence(
            text="LLM agents with structured planning show 30% fewer errors on complex tasks.",
            score=_good_score(),
            subquestion_index=0,
        )
        return [ev]

    def test_returns_research_report(self):
        report = ReportSynthesizer().synthesize(_plan(), self._scored_evidence())
        assert isinstance(report, ResearchReport)

    def test_report_has_executive_summary(self):
        report = ReportSynthesizer().synthesize(_plan(), self._scored_evidence())
        assert len(report.executive_summary) > 0

    def test_report_has_findings(self):
        report = ReportSynthesizer().synthesize(_plan(), self._scored_evidence())
        assert len(report.findings) >= 1

    def test_report_has_citations(self):
        report = ReportSynthesizer().synthesize(_plan(), self._scored_evidence())
        assert len(report.citations) >= 1

    def test_uncovered_subquestion_creates_limitation(self):
        plan = _plan()
        plan.subquestions.append(
            SubQuestion(
                question="What are the counterarguments?",
                rationale="Balance",
                required_evidence_types=[],
                verification_criteria=[],
            )
        )
        report = ReportSynthesizer().synthesize(plan, self._scored_evidence())
        assert len(report.limitations) >= 1

    def test_low_quality_evidence_excluded(self):
        bad = _evidence(text="Weak vague claim about agents.")
        bad.score = EvidenceScore(0.05, 0.05, 0.05, 0.05, 0.05)
        report = ReportSynthesizer().synthesize(_plan(), [bad])
        assert all("Weak vague" not in f for f in report.findings)

    def test_citations_deduplicated(self):
        ev1 = _evidence("src-1", text="First piece about LLMs.", score=_good_score())
        ev2 = _evidence("src-1", text="Second piece from same source.", score=_good_score())
        report = ReportSynthesizer().synthesize(_plan(), [ev1, ev2])
        source_ids = [c.source_id for c in report.citations]
        assert len(source_ids) == len(set(source_ids))

    def test_evidence_used_reflects_usable_items(self):
        good = _evidence("g", text="Good evidence about LLM agents accuracy.", score=_good_score())
        bad = _evidence("b", text="Poor evidence.", score=EvidenceScore(0.01, 0.01, 0.01, 0.01, 0.01))
        report = ReportSynthesizer().synthesize(_plan(), [good, bad])
        used_ids = {ev.source_id for ev in report.evidence_used}
        assert "g" in used_ids
        assert "b" not in used_ids


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------


class TestClaimExtractor:

    def test_extracts_multiple_claims(self):
        text = (
            "LLM agents reduce errors by 30 percent. "
            "Chain-of-thought prompting improves accuracy significantly. "
            "Retrieval-augmented generation grounds answers in evidence."
        )
        claims = ClaimExtractor().extract(text)
        assert len(claims) >= 2

    def test_short_sentences_filtered(self):
        text = "Yes. No. LLM agents improve accuracy by 18 percent on benchmark tasks."
        claims = ClaimExtractor().extract(text)
        assert all(len(c.text) >= ClaimExtractor._MIN_CLAIM_LENGTH for c in claims)

    def test_quantitative_flag_for_numeric_text(self):
        claims = ClaimExtractor().extract("Accuracy improved by 18 percent on the test set.")
        assert any(c.is_quantitative for c in claims)

    def test_qualitative_text_not_quantitative(self):
        claims = ClaimExtractor().extract("The research methodology was thorough and well-designed.")
        assert all(not c.is_quantitative for c in claims)


class TestClaimVerifier:

    def test_matching_claim_is_supported(self):
        verifier = ClaimVerifier()
        ev = _evidence(text="LLM agents show improved reliability with planning and tool-use frameworks.")
        ev.score = _good_score()
        claim = Claim(text="LLM agents show improved reliability with planning frameworks.")
        result = verifier.verify(claim, [ev])
        assert result.status in {VerificationStatus.SUPPORTED, VerificationStatus.PARTIALLY_SUPPORTED}

    def test_unrelated_claim_is_unsupported(self):
        verifier = ClaimVerifier()
        ev = _evidence(text="Climate science shows increasing global temperatures.")
        claim = Claim(text="Quantum computing will replace classical algorithms within a decade.")
        result = verifier.verify(claim, [ev])
        assert result.status == VerificationStatus.UNSUPPORTED

    def test_verify_report_returns_summary(self):
        ev = _evidence(
            text="LLM agents improve research accuracy with retrieval and grounding techniques.",
            score=_good_score(),
        )
        report = ResearchReport(
            question="How do LLM agents work?",
            executive_summary="LLM agents improve accuracy with retrieval grounding techniques.",
            findings=["LLM research agents require careful evidence management and grounding."],
            limitations=[],
            citations=[],
            evidence_used=[ev],
        )
        summary = ClaimVerifier().verify_report(report)
        assert summary.total_claims >= 1
        total = summary.supported + summary.partially_supported + summary.unsupported + summary.contradicted
        assert total == summary.total_claims

    def test_support_rate_in_range(self):
        ev = _evidence(text="Research evidence supports claims made in this verification test.", score=_good_score())
        report = ResearchReport(
            question="Test?",
            executive_summary="Research evidence supports claims made in this verification test.",
            findings=[],
            limitations=[],
            citations=[],
            evidence_used=[ev],
        )
        summary = ClaimVerifier().verify_report(report)
        assert 0.0 <= summary.support_rate <= 1.0

    def test_unsupported_rate_in_range(self):
        ev = _evidence(text="Unrelated text about weather and climate patterns in the ocean.")
        ev.score = _good_score()
        report = ResearchReport(
            question="Test?",
            executive_summary="Quantum mechanics underpins supercomputer architectures globally.",
            findings=[],
            limitations=[],
            citations=[],
            evidence_used=[ev],
        )
        summary = ClaimVerifier().verify_report(report)
        assert 0.0 <= summary.unsupported_rate <= 1.0


# ---------------------------------------------------------------------------
# End-to-end integration
# ---------------------------------------------------------------------------


class TestEndToEndPipeline:

    def test_full_pipeline_runs_without_error(self):
        question = ResearchQuestion("How reliable are LLM agents?", domain="technical")
        plan = ResearchPlanner().plan(question)
        raw = MockRetriever().retrieve(question.question, top_k=5)
        scored = EvidenceEvaluator().evaluate_batch(raw, question.question)
        report = ReportSynthesizer().synthesize(plan, scored)
        summary = ClaimVerifier().verify_report(report)

        assert report.executive_summary
        assert isinstance(summary.total_claims, int)

    def test_pipeline_report_has_citations(self):
        question = ResearchQuestion("What reduces hallucination in LLMs?", domain="technical")
        plan = ResearchPlanner().plan(question)
        raw = MockRetriever().retrieve(question.question, top_k=5)
        scored = EvidenceEvaluator().evaluate_batch(raw, question.question)
        report = ReportSynthesizer().synthesize(plan, scored)

        assert len(report.citations) >= 1
        for c in report.citations:
            assert c.source_id
            assert c.source_title

    def test_verification_counts_are_consistent(self):
        question = ResearchQuestion("What is retrieval-augmented generation?", domain="technical")
        plan = ResearchPlanner().plan(question)
        raw = MockRetriever().retrieve("retrieval augmented generation grounding", top_k=5)
        scored = EvidenceEvaluator().evaluate_batch(raw, "retrieval augmented generation")
        report = ReportSynthesizer().synthesize(plan, scored)
        summary = ClaimVerifier().verify_report(report)

        total = (
            summary.supported
            + summary.partially_supported
            + summary.unsupported
            + summary.contradicted
        )
        assert total == summary.total_claims

    def test_pipeline_produces_limitations_when_evidence_sparse(self):
        question = ResearchQuestion("Niche topic with sparse corpus coverage", domain="unknown")
        plan = ResearchPlanner().plan(question)
        raw = MockRetriever().retrieve("niche sparse topic", top_k=5)
        scored = EvidenceEvaluator().evaluate_batch(raw, "niche sparse topic")
        report = ReportSynthesizer().synthesize(plan, scored)

        # Sparse retrieval should produce at least one limitation note.
        assert len(report.limitations) >= 1
