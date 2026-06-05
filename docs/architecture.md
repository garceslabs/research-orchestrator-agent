# Architecture

## System overview

Research Orchestrator Agent coordinates a structured research workflow from user question to verified answer.

```text
User Research Question
        |
        v
Research Planner
        |
        v
Query Generator
        |
        v
Retrieval Layer
        |
        v
Source Evaluator
        |
        v
Evidence Store
        |
        v
Synthesis Agent
        |
        v
Verification Agent
        |
        v
Cited Final Answer
```

## Core components

### Research Planner
Transforms a user question into a research plan with subquestions, assumptions, required evidence, and verification criteria.

### Query Generator
Creates targeted search or retrieval queries for each subquestion.

### Retrieval Layer
Connects to search APIs, document stores, vector databases, local files, or academic corpora.

### Source Evaluator
Scores evidence based on relevance, credibility, freshness, specificity, and conflict with other sources.

### Evidence Store
Keeps source snippets, metadata, citation references, and extracted claims.

### Synthesis Agent
Composes a structured answer grounded in retrieved evidence.

### Verification Agent
Checks whether each major claim is supported, flags uncertainty, and detects missing evidence.

### Citation Manager
Maintains traceable links between final claims and source evidence.

## Reliability principles

- Separate planning from synthesis
- Store evidence before answer generation
- Distinguish claims from sources
- Verify final answers against evidence
- Flag uncertainty instead of hallucinating
- Prefer source diversity and freshness
- Make citation coverage measurable

## Evaluation dimensions

- Citation precision
- Citation recall
- Unsupported claim rate
- Source relevance
- Answer completeness
- Conflict handling
- Freshness awareness
- Hallucination resistance

## Future extensions

- Academic paper mode
- Web research mode
- Local document mode
- Multi-hop question answering
- Claim-level verification
- Research memory
- Benchmark dataset for research quality
