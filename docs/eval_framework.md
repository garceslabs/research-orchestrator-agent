# Evaluation Framework

## Goal

Evaluate whether the research agent produces useful, grounded, and verifiable answers.

## Core metrics

### Citation precision
Measures whether cited evidence actually supports the claim it is attached to.

### Citation recall
Measures whether major claims in the answer include citations.

### Unsupported claim rate
Counts claims that are not supported by stored evidence.

### Source relevance
Measures whether retrieved sources answer the original question or subquestion.

### Source quality
Scores credibility, specificity, recency, and independence of sources.

### Conflict handling
Checks whether the agent identifies conflicting evidence instead of smoothing it over.

### Answer completeness
Measures whether the final answer covers the planned subquestions.

### Uncertainty quality
Evaluates whether uncertainty is explicit, calibrated, and useful.

## Suggested eval dataset

Each evaluation item should include:

```yaml
question: string
expected_subquestions:
  - string
required_evidence_types:
  - primary_source
  - recent_source
  - technical_source
known_pitfalls:
  - outdated_information
  - weak_source
  - unsupported_generalization
rubric:
  citation_precision: 0-5
  completeness: 0-5
  conflict_handling: 0-5
  uncertainty_quality: 0-5
```

## Evaluation workflow

1. Run the research workflow.
2. Store all retrieved evidence.
3. Extract final answer claims.
4. Match claims to evidence.
5. Score citation quality.
6. Identify unsupported claims.
7. Produce an evaluation report.

## Future extensions

- LLM-as-judge with rubric constraints
- Human review calibration set
- Pairwise answer comparison
- Source diversity scoring
- Freshness regression tests
