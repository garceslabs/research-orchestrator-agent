from research_agent.planner import Evidence, EvidenceVerifier, ResearchPlanner, ResearchQuestion


def test_research_planner_creates_subquestions():
    planner = ResearchPlanner()
    plan = planner.plan(ResearchQuestion("How reliable are LLM agents?"))

    assert plan.question == "How reliable are LLM agents?"
    assert len(plan.subquestions) >= 3


def test_evidence_verifier_accepts_relevant_evidence():
    verifier = EvidenceVerifier()
    evidence = [Evidence(source_id="src-1", text="Relevant source", relevance_score=0.9)]

    assert verifier.has_sufficient_evidence(evidence) is True


def test_evidence_verifier_rejects_weak_evidence():
    verifier = EvidenceVerifier()
    evidence = [Evidence(source_id="src-1", text="Weak source", relevance_score=0.2)]

    assert verifier.has_sufficient_evidence(evidence) is False
