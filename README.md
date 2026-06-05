# Research Orchestrator Agent

Agentic research system for planning, retrieval, evidence synthesis, citation tracking, and answer verification.

## Why this project exists

LLMs are useful for research, but unreliable when they skip evidence, overgeneralize, cite weak sources, or synthesize unsupported claims. This project builds a research agent that treats evidence as a first-class object: every finding is grounded, every claim is verified, and gaps are named explicitly.

The goal is to demonstrate senior AI engineering judgment around agentic workflows, retrieval, grounding, verification, and factual reliability.

## What this project showcases

- Research planning and task decomposition
- Retrieval-augmented generation (deterministic mock corpus, extensible to live backends)
- Multi-dimensional evidence scoring (relevance, credibility, freshness, specificity, independence)
- Citation-aware synthesis with deduplication
- Claim-level verification with support classification
- Uncertainty surfacing (limitations, unsupported-claim rate, support rate)
- Production-style repo structure with full pytest coverage

## Repository structure

```text
research-orchestrator-agent/
├── README.md
├── docs/
│   ├── architecture.md
│   ├── implementation_notes.md
│   ├── project_description.md
│   └── eval_framework.md
├── src/
│   └── research_agent/
│       ├── __init__.py          # Public interface / re-exports
│       ├── models.py            # Core data models
│       ├── planner.py           # ResearchPlanner
│       ├── retrieval.py         # RetrieverBase + MockRetriever
│       ├── evidence.py          # EvidenceEvaluator
│       ├── synthesis.py         # ReportSynthesizer
│       └── verification.py      # ClaimExtractor + ClaimVerifier
├── tests/
│   └── test_research_workflow.py
├── pyproject.toml
└── .gitignore
```

## Pipeline

```
ResearchQuestion
      │
      ▼
ResearchPlanner           → ResearchPlan (5 subquestions, assumptions, scope)
      │
      ▼
MockRetriever             → list[Evidence]  (keyword-ranked, no external APIs)
      │
      ▼
EvidenceEvaluator         → Evidence with EvidenceScore
                             (relevance · credibility · freshness · specificity · independence)
      │
      ▼
ReportSynthesizer         → ResearchReport
                             (executive summary · findings · limitations · citations)
      │
      ▼
ClaimVerifier             → VerificationSummary
                             (support rate · unsupported-claim list · per-claim status)
```

## Quick start

```python
from research_agent import (
    ResearchQuestion, ResearchPlanner, MockRetriever,
    EvidenceEvaluator, ReportSynthesizer, ClaimVerifier,
)

question = ResearchQuestion("How reliable are LLM agents?", domain="technical")
plan     = ResearchPlanner().plan(question)
raw      = MockRetriever().retrieve(question.question, top_k=5)
scored   = EvidenceEvaluator().evaluate_batch(raw, question.question)
report   = ReportSynthesizer().synthesize(plan, scored)
summary  = ClaimVerifier().verify_report(report)

print(report.executive_summary)
print(f"Support rate: {summary.support_rate:.0%}")
print(f"Unsupported claims: {summary.unsupported}")
```

## Running tests

```bash
python3 -m pytest tests/ -v
```

All 44 tests are deterministic and require no external API access.

## Key design decisions

- **Separation of concerns**: planner, retrieval, scoring, synthesis, and verification are independent stages with clean interfaces.
- **Evidence-first**: synthesis reads scored evidence; it does not generate claims from thin air.
- **Deterministic by default**: every component works without LLM or network calls. LLM backends can be swapped in without changing the pipeline interface.
- **Explicit uncertainty**: limitations, low-credibility sources, and uncovered subquestions are surfaced in the report rather than silently elided.

## Roadmap

- [x] Core data models
- [x] ResearchPlanner with 5-part decomposition
- [x] MockRetriever with keyword-ranked corpus
- [x] EvidenceEvaluator with 5-dimension scoring
- [x] ReportSynthesizer with citation tracking
- [x] ClaimVerifier with support classification
- [x] Full pytest suite (44 tests)
- [ ] LLM-backed planner and synthesis (structured output)
- [ ] Semantic retrieval (vector store / embeddings)
- [ ] Web search retrieval backend
- [ ] LLM-as-judge claim verification
- [ ] Benchmark eval dataset with rubric scoring
- [ ] Citation precision / recall metrics

## Positioning

Designed for Staff AI Engineer, Applied AI Engineer, AI Research Engineer, and AI Platform roles focused on reliable agentic systems.
