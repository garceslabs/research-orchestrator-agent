# Implementation Notes

Design decisions and tradeoffs for the Research Orchestrator Agent.

## Architecture philosophy

The pipeline is split into five independent stages — plan, retrieve, score, synthesize, verify — each with a clean interface. This makes individual stages swappable (e.g., replace the mock retriever with a vector store) without touching the rest of the pipeline. It also makes testing each stage in isolation straightforward.

## Data models (`models.py`)

**Why dataclasses instead of Pydantic?**  
The project has zero runtime dependencies. Dataclasses cover all the modeling needs (type annotations, defaults, immutability via `frozen=True`). Pydantic would add validation sugar but at the cost of a dependency and runtime import overhead. The interface is compatible with Pydantic — swapping is a one-line change per model if validation becomes necessary.

**`frozen=True` on `ResearchQuestion` and `SourceMetadata`**  
These are value objects that should not be mutated after creation. Freezing them makes that intent explicit and allows hashing.

**Mutable `Evidence` and `ResearchReport`**  
Evidence accumulates a score in a second pass (post-retrieval scoring). Making it mutable avoids creating a copy of every evidence item just to attach a score. The tradeoff is that callers must not rely on evidence being immutable after `evaluate()` is called.

**`EvidenceScore.composite` as a property**  
The weighted composite is derived from the five dimension scores, so it belongs on the object rather than being computed externally. The weights (35/25/15/15/10) reflect the typical relative importance of relevance > credibility > freshness ≈ specificity > independence. These weights should be tunable in a production system.

## Planner (`planner.py`)

**Rule-based decomposition vs. LLM decomposition**  
The planner uses a fixed five-question template (baseline, supporting evidence, counterarguments, citation-critical claims, remaining gaps). This is deterministic and requires no external calls. The tradeoff is that the subquestions are generic rather than tailored to the specific question.

A production planner would call an LLM with a structured-output schema. The interface (`plan(question) → ResearchPlan`) stays identical, so the swap is internal to the class.

**Why five subquestions?**  
The five categories cover the key failure modes of naive LLM research: missing baseline context, ignoring counterevidence, uncited claims, and unacknowledged uncertainty. Fewer subquestions risk missing a dimension; more add noise without a concrete corpus to retrieve from.

## Retrieval (`retrieval.py`)

**Mock corpus with keyword overlap scoring**  
The mock corpus contains eight documents relevant to AI/LLM research. Retrieval uses Jaccard-like keyword overlap (normalized by geometric mean of set sizes). This is fully deterministic and sufficient to demonstrate the pipeline.

The `RetrieverBase` abstract class defines the interface. Replacing `MockRetriever` with a semantic retriever (e.g., vector store with cosine similarity) or a web search retriever requires only implementing `retrieve(query, top_k) → list[Evidence]`.

**Why keyword overlap instead of TF-IDF or BM25?**  
Both would require either an external library or significant implementation overhead. The portfolio goal is to show the pipeline architecture, not the retrieval algorithm. The mock corpus is small enough that keyword overlap produces sensible rankings.

## Evidence evaluation (`evidence.py`)

**Five-dimension scoring**  
Relevance, credibility, freshness, specificity, and independence are scored independently. This makes the scoring logic transparent and auditable — an engineer can inspect each dimension rather than a single opaque score.

- **Relevance**: keyword overlap between evidence text and the query. Simple, transparent, no external call.
- **Credibility**: type-based lookup (`ACADEMIC_PAPER → 0.90`, `NEWS_ARTICLE → 0.55`). A production system would incorporate domain reputation, citation count, or peer-review status.
- **Freshness**: linear decay from publication date to a configurable horizon (default 5 years). The horizon should be domain-specific (e.g., 1 year for AI, 20 years for history).
- **Specificity**: proxy via numeric character density and quantitative language. Imperfect but stable. A more sophisticated version would use NER or semantic parsing.
- **Independence**: penalises over-represented source domains within the evidence set. Prevents a report grounded entirely in one domain from appearing highly supported.

**Mutation pattern in `evaluate()`**  
`evaluate()` mutates the passed `Evidence` object and also returns it, for chaining convenience. This is a pragmatic choice given the pipeline's linear flow. A pure functional approach would copy the object, but that's unnecessary overhead here.

## Synthesis (`synthesis.py`)

**Template-based vs. LLM-based synthesis**  
The synthesizer assembles findings by selecting the best-scoring evidence per subquestion, then building citations and limitations from what is or isn't covered. There is no generative language model in this step.

This is intentional for the portfolio context: it keeps the system fully self-contained and demonstrates that the pipeline architecture is sound independently of whether an LLM is involved in the synthesis step.

In production, the synthesizer would call an LLM with the evidence list as context and a structured-output schema for `ResearchReport`. The interface stays the same.

**Composite threshold for usable evidence (`MIN_COMPOSITE = 0.30`)**  
Evidence below this threshold is excluded from findings and citations. This prevents low-quality sources from polluting the report. The threshold is conservative; a production system would tune it per domain.

**Citation deduplication**  
Multiple evidence items from the same `source_id` produce a single citation entry. This mirrors how academic citations work and avoids inflating the apparent source count.

## Verification (`verification.py`)

**Sentence-splitting as claim extraction**  
Splitting on `.` is a rough approximation of claim extraction. It correctly handles simple sentences but will merge or split compound sentences incorrectly. An LLM with a structured-output prompt ("extract atomic factual claims from this text") would perform far better and is the intended production replacement.

**Keyword-overlap support classification**  
Support is classified via overlap between claim tokens and evidence tokens, with two thresholds (`STRONG_SUPPORT = 0.40`, `PARTIAL_SUPPORT = 0.15`). This is deterministic and does not require semantic understanding.

The key failure mode is false positives: two texts that share keywords but make opposite claims will appear to support each other. A semantic similarity model or LLM-as-judge approach would fix this at the cost of external calls.

**`VerificationSummary.support_rate`**  
Partially supported claims count at 0.5 weight. This reflects real-world ambiguity: evidence rarely gives binary support. The rate gives a single number that summarises answer reliability.

## Testing strategy

All 44 tests are deterministic and make no external calls. Tests are organized by component (`TestResearchPlanner`, `TestMockRetriever`, etc.) plus a `TestEndToEndPipeline` suite that exercises the full chain.

Coverage priorities:
1. Correctness of scoring logic (especially edge cases: unknown date, no evidence, all same domain)
2. Data integrity (citations deduplicated, evidence_used excludes low-quality items)
3. End-to-end consistency (verification counts sum correctly, report has expected structure)

## What to build next

1. **LLM planner**: replace the template-based decomposer with a structured-output LLM call. Use the same `ResearchPlan` schema for the response.
2. **Semantic retrieval**: integrate a vector store (e.g., FAISS or ChromaDB) with sentence embeddings. `MockRetriever` and the real retriever share `RetrieverBase`.
3. **LLM synthesis**: use the evidence list as a RAG context window. Constrain the LLM to cite only sources in `evidence_used`.
4. **LLM-as-judge verification**: replace keyword overlap with an LLM prompt that checks whether claim text is entailed by evidence text.
5. **Eval dataset**: a small benchmark of (question, expected_subquestions, ground_truth_evidence, expected_claims) tuples for regression testing the pipeline end-to-end.
