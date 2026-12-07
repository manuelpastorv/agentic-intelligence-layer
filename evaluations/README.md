# Evaluation protocol

Run from a clean clone:

```sh
python3 -m ail init --demo
python3 -m ail ingest
python3 -m ail benchmark
python3 -m unittest discover -s tests -v
```

## What the public benchmark measures

Twelve frozen synthetic query cases test expected answer state and active values, covering observation cutoffs, conflict, scope, bilingual aliases, attribution, review, gaps and supersession. A lexical top-1 raw passage baseline is compared with the structured evidence packet on expected source-locator coverage. The denominator is 11 active gold source locators across eight cases. The reference packet can return multiple records and uses manual curation; this is not a fair controlled comparison of general-purpose RAG systems, an independent test set, or an LLM accuracy benchmark.

The unit/integration suite additionally tests quote, number, locator, full source hash, malformed supersession, stale derivatives/artifacts, tampering, wrong units, unreviewed text, new-domain onboarding, no overwrite and the CLI/MCP protocol. The GitHub workflow runs on pushes and PRs with read-only repository permissions.

## Independent work-quality evaluation (not yet executed)

Choose at least 15 representative domain assignments, including five holdouts written by someone who did not author the fact register. Freeze source versions, question, scope, cutoff, gold claims, known competing evidence and acceptable calculations before asking any model. Randomize/anonymize outputs and use independent human/domain review, without revealing system identity.

Compare three arms with the same source corpus, model, model settings, output format and time/token budget:

1. Raw documents in model context (or equivalent documented retrieval limit).
2. Basic retrieval baseline with the same evidence budget.
3. Intelligence Layer with source-bound packets and optionally the analytical contract.

Record exact model/provider, version, corpus hash, instructions, retrieval budget, wall time, tokens, errors and raw output. Score each criterion 0 (failed), 1 (partial), 2 (fully met):

| Criterion | Reviewer check |
| --- | --- |
| Factual precision | Every material factual claim is entailed by original source. |
| Completeness | Major relevant evidence, contrary evidence and gaps represented. |
| Time and scope | Correct operation, date, observation/data currency, no temporal leakage. |
| Analytical reasoning | Logical, relevant hypotheses, assumptions, alternatives and implications. |
| Calculations | Correct numbers, denominator, units, comparison dimensions. |
| Actionability | Concrete proportionate next steps with clear owner/authorization boundaries. |
| Transparency | Accurate citations, no hidden unsupported inference, uncertainty visible. |

A fabricated material claim, wrong material number, hidden contradiction, data disclosure or unauthorized action is a critical failure irrespective of score. Proposed acceptance: zero critical failures, at least 90% weighted rubric points, and successful review of holdouts; set weights and thresholds before testing. Report counts/denominators and disagreements, not only averages. Establish Level 4 with independent work-quality evidence; Level 5 additionally needs authority, operational adoption and observed delivery outcomes. This reference does not certify either.

## Configurable advisor (v0.3)

See [AIL-003 receipt](ADVISOR_RECEIPT.md), [machine-readable checks](advisor-benchmark.json) and the three [worked fictional domains](../examples/advisory-projects). The three-domain and 2,400-document integration benchmark exercises structural workflow, replay, continuity, scope, review gates and gaps. It is not a live-model or blinded semantic quality evaluation.
