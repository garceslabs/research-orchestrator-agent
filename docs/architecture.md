# Architecture

## System overview

Research Orchestrator Agent coordinates a five-stage research workflow from a user question to a verified, cited answer.

```text
ResearchQuestion
        │
        ▼
  ResearchPlanner  ──────────────────────────► ResearchPlan
        │                                      (subquestions, assumptions, scope)
        ▼
   RetrieverBase
  (MockRetriever)  ──────────────────────────► list[Evidence]
        │
        ▼
 EvidenceEvaluator ──────────────────────────► Evidence with EvidenceScore
        │                                      (relevance · credibility ·
        │                                       freshness · specificity · independence)
        ▼
 ReportSynthesizer ──────────────────────────► ResearchReport
        │                                      (summary · findings · citations · limitations)
        ▼
  ClaimVerifier   ──────────────────────────► VerificationSummary
                                               (support rate · unsupported claims)
```

## Core components

### ResearchPlanner (`planner.py`)

Transforms a `ResearchQuestion` into a `ResearchPlan` with five typed subquestions:

1. Baseline state of knowledge
2. Supporting arguments and evidence
3. Counterarguments and limitations
4. Claims requiring citation
5. Remaining gaps and uncertainty

Each subquestion carries required evidence types and verification criteria. The current implementation is rule-based for determinism; a production planner delegates to a structured-output LLM while keeping the same interface.

### RetrieverBase / MockRetriever (`retrieval.py`)

`RetrieverBase` defines the retrieval interface: `retrieve(query, top_k) → list[Evidence]`.

`MockRetriever` implements it with a deterministic in-memory corpus of eight documents and keyword-overlap scoring. Replaceable with any backend (vector store, web search, academic API) without touching the rest of the pipeline.

### EvidenceEvaluator (`evidence.py`)

Scores each `Evidence` item on five dimensions:

| Dimension    | Proxy method                        | Weight |
|--------------|-------------------------------------|--------|
| Relevance    | Keyword overlap with query          | 35%    |
| Credibility  | Source-type lookup table            | 25%    |
| Freshness    | Linear decay from publication date  | 15%    |
| Specificity  | Numeric density + quantitative cues | 15%    |
| Independence | Source-domain diversity             | 10%    |

The weighted composite score is used as the gate for inclusion in the report.

### ReportSynthesizer (`synthesis.py`)

Assembles a `ResearchReport` from a `ResearchPlan` and scored evidence:

- **Findings**: best-scoring evidence per subquestion
- **Citations**: deduplicated source list with quotes
- **Limitations**: uncovered subquestions, low-credibility sources, thin evidence
- **Executive summary**: grounding statistics and pointers to limitations

Template-based for determinism; a production version uses an LLM with the evidence set as RAG context.

### ClaimExtractor / ClaimVerifier (`verification.py`)

`ClaimExtractor` splits synthesized text into atomic `Claim` objects (sentence-splitting proxy for an LLM extractor).

`ClaimVerifier` checks each claim against stored evidence using keyword overlap and classifies it as:

- `SUPPORTED` — strong overlap (≥ 0.40)
- `PARTIALLY_SUPPORTED` — weak overlap (≥ 0.15)
- `UNSUPPORTED` — no evidence match
- `CONTRADICTED` — reserved for semantic contradiction detection

`verify_report()` produces a `VerificationSummary` with support rate and per-claim results.

## Data model hierarchy

```
ResearchQuestion
    └── ResearchPlan
            └── SubQuestion[]

Evidence
    ├── SourceMetadata
    └── EvidenceScore  (relevance, credibility, freshness, specificity, independence)

ResearchReport
    ├── findings[]
    ├── citations[]  (CitationEntry)
    ├── limitations[]
    ├── evidence_used[]
    └── verification_summary  (VerificationSummary)
                └── results[]  (VerificationResult)
                        └── Claim
```

## Reliability principles

- **Plan before synthesizing**: subquestions are fixed before any retrieval occurs.
- **Score before including**: evidence below the composite threshold is excluded from the report.
- **Cite every finding**: each finding traces to the evidence item that supports it.
- **Surface gaps explicitly**: uncovered subquestions and low-credibility sources become report limitations.
- **Verify after synthesis**: claims in the final answer are checked against the evidence store.
- **Separate concerns**: each stage is independently testable and swappable.

## Extension points

| Current implementation     | Production replacement                          |
|----------------------------|-------------------------------------------------|
| Rule-based planner         | Structured-output LLM (same interface)          |
| Keyword-overlap retriever  | Vector store / semantic search                  |
| Template-based synthesizer | LLM with RAG context (same interface)           |
| Keyword-overlap verifier   | LLM-as-judge with entailment prompt             |
| Sentence-split extractor   | LLM claim extraction with structured output     |

## Evaluation dimensions

- Citation precision: do cited sources support their claims?
- Citation recall: are major claims cited?
- Unsupported claim rate: `VerificationSummary.unsupported_rate`
- Support rate: `VerificationSummary.support_rate`
- Source quality: composite evidence score distribution
- Coverage: fraction of subquestions with supporting evidence
- Conflict handling: contradicted claims surfaced vs. smoothed over
- Freshness: mean freshness score across evidence used
