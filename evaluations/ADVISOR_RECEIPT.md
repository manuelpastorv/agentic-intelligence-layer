# AIL-003 execution receipt — v0.3

Scope: the public, fictional, model-independent reference. See [contract](../ADVISOR_CONTRACT.md).

## Measured acceptance

| Suite | Result |
| --- | ---: |
| Unit and integration tests (including existing tests) | 63/63 |
| Original engagement benchmark | 12/12 |
| Organization benchmark, 2,400 documents | 35/35 |
| Advisor benchmark, three domains plus organization integration | 64/64 |

All executed locally from the modified reference and repeated successfully from an anonymous fresh clone of published implementation commit [`1d909cd`](https://github.com/manuelpastorv/agentic-intelligence-layer/commit/1d909cd4c5617db9c53468441a4b1b4fa39fab0e). The clean-clone public-policy demo also produced its expected brief and critical gap. The Python 3.10 / 3.13 [GitHub Actions acceptance run](https://github.com/manuelpastorv/agentic-intelligence-layer/actions/runs/47720782056) completed successfully. The independent organization-scale benchmark retains its existing 12,000-document receipt; v0.3 reran the 2,400-document case. [Machine-readable advisory results](advisor-benchmark.json) include individual checks and local fixture timings, not model latency or human onboarding time.

| Hypothetical domain | Actual prepared evidence | Critical gap | Authored reference recommendation | Simulated owner outcome |
| --- | ---: | --- | --- | --- |
| Public policy | 4 replayed citations | Conflicting 11 / 12 completed shelters | Conditional | Deferred |
| Business | 3 replayed citations | Verified margin unavailable | Conditional | Deferred |
| Research | 3 replayed citations | No detected required-lane gap | Propose planning a controlled study | Selected (planning only) |

The 2,400-document advisory integration attaches to the same existing corpus, selects a configured analyst principal with access to 1,999 documents, retrieves all five expected cross-area metric passages, replays ten citations, and marks the restricted personnel lane as a critical gap. No personnel snippets enter the packet.

In all three domains, the harness confirms that unknown references, missing option criteria, approved action statuses and wrong run IDs are rejected; explicit decision ownership is enforced; self-review cannot pass the independent rubric; the last decision and a reviewed method lesson persist; and changing a synchronized document invalidates old tasks. The public-policy case rejects concealment of known competing claims. Business and public-policy cases reject unqualified recommendations and conditional selection. Additional unit tests check artifact mutation, profile/policy changes, source access, attach/no-overwrite, review authority and stale tasks.

## What is demonstrated and what is not

- A public clone can be configured into different decision workflows without changing the engine. Inspect actual fixtures, per-domain source documents, profiles, authored draft and generated Markdown in [examples/advisory-projects](../examples/advisory-projects).
- All decision-owner and reviewer confirmations in the benchmark are **simulated assertions**. The score produced with synthetic rubric inputs is a test of scoring logic, not a measure of analysis quality. Source hashes and evidence IDs establish integrity, not entailment or truth.
- No live model generated these drafts. No provider compatibility comparison, independent reviewer assessment, blinded holdout or claim of superiority to any commercial assistant has been performed.
- The tested implementation is a single trusted local operator reference, not an authenticated multi-user service.
- The next empirical milestone is to recruit independent practitioners to onboard their own projects and score previously unseen real (private) tasks against the agreed criteria, comparing with a simple retrieval-only baseline, measuring setup time, correction rates, decision usefulness and semantic errors.

## Reproduce

```sh
git clone https://github.com/manuelpastorv/agentic-intelligence-layer.git
cd agentic-intelligence-layer
python3 -m unittest discover -s tests -v
python3 -m ail advisor benchmark --workspace workspaces/acceptance-advisor
python3 -m ail org benchmark --documents 2400 --workspace workspaces/acceptance-org
python3 -m ail init --demo
python3 -m ail ingest
python3 -m ail benchmark
```

The GitHub Actions matrix runs Python 3.10 and 3.13, existing acceptance and the new advisory benchmark. No credentials or externally hosted model needed.
