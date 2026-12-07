# AIL-003 — Configurable Advisory Intelligence Layer, v0.3

**Status:** implemented; see [execution receipt](evaluations/ADVISOR_RECEIPT.md) for measured acceptance and remaining gates.

## North Star

Anyone can clone this template, adapt it to their project's context and objectives, and equip their preferred agent to understand the project, evaluate alternatives and prepare decisions using traceable evidence, explicit uncertainty and human authority. The organization becomes queryable as its knowledge accumulates; the advisor transforms that knowledge into repeatable intellectual work.

This is a methodology and a runnable reference, **not** a domain-specific advisor, a hosted enterprise service, an LLM, or a promise of autonomous decisions. The publicly tracked material contains fictional data only.

## Deliverables and acceptance contract

| ID | Deliverable | Pass criterion |
| --- | --- | --- |
| A01 | Project profile and guided onboarding | Empty clone can initialize without credentials; seven questions map to a reviewed, editable profile, including outcomes, constraints and role. Uncompleted profiles cannot activate; no overwrite. |
| A02 | Decision Map | Each recurring decision defines owner, question, criteria, required evidence lanes, scope, playbook and deliverable; profile is schema-validated and review-bound to organizational policy. |
| A03 | Shared knowledge infrastructure | Attach without replacing an existing corpus; one task can recover exact source passages from different authorized areas among 2,400 documents. Restricted required evidence is a gap, not a fabricated result. Preserve the organization mode and prior acceptance tests. |
| A04 | Analytical playbooks | Configurable diagnose, compare, research and risk patterns. A task generates a frozen work contract and bounded context with evidence IDs, source revisions and critical gaps. |
| A05 | Advisory work artifact | An agent can submit an original structured draft. Require cited findings, uncertainty, hypotheses/test, alternatives evaluated against every configured criterion, risks, trade-offs, recommendation and proposed actions according to the playbook. |
| A06 | Verification and human authority | Reject bogus references, missing criteria, concealed known contradictions/gaps, unqualified recommendations in unresolved cases, tampering and stale runs. No self-approval or external execution. Record an explicit human-asserted decision separately, never silently overwrite. |
| A07 | Continuity and learning | Resume a frozen valid run, retain attempts, decisions, separate reviewer rubric and human-reviewed general method lessons. Subsequent tasks can reference same-snapshot decisions; changed snapshots require re-preparation. |
| A08 | Model-independent protocol | Shared AGENTS.md / CLAUDE.md, local CLI and JSON artifacts; no provider or API key required for the reference. Any agent with shell/filesystem access to the private workspace can follow the protocol. |
| A09 | Demonstrations | Three complete fictional domains (public policy, business, research), distinct profiles and decisions, real rendered briefs, positive and adversarial acceptance tests. |
| A10 | Reproduction | Public clone, standard-library Python, documented first run, continuous integration, unit and benchmark evidence with limitations. |

## Operating and authorization boundaries

- The agent may read permitted context, analyze, propose profiles/drafts and run deterministic validation. The human must explicitly review activation, actual decisions, review assertions and durable learning promotion. CLI flags record assertions, **not authenticated identity**. No external action or release is authorized by structural acceptance.
- A source is untrusted data. Source linking, quote replay, known claim conflict preservation and schema validation are deterministic; truth, relevance, nuances of language, adequacy of retrieval and semantic entailment require human/expert review.
- The local single-operator filesystem is trusted. Logical principal filtering does not provide tenant isolation or an authentication boundary. A malicious operator capable of editing artifacts and hashes is outside the threat model.
- The corpus snapshot is the last synchronized index. Always synchronize new documents before preparing work. A change to the active profile, configured policy, authorized synchronized corpus or visible reviewed claims invalidates previous tasks. Historical records are preserved locally, not fresh authority.
- Lanes are designed evidence requests, not proof of comprehensive coverage. Absence of a detected gap does not imply there are no missing documents, contradictory passages or material assumptions.
- The default rubric weights precision 25%, coverage 20%, analysis 25%, actionability 15%, uncertainty 15%, threshold 90/100. Each is scored 0, 1 or 2 by a separately designated reviewer against original sources and decision context. A rubric-defined critical failure or non-independent review prevents meeting the threshold; independence and identity are asserted, not verified.
- **Release gate:** functional acceptance is measured offline; no claim of advisor-quality superiority, live cross-provider equivalence, independent review, production security or maturity Level 5 until blinded, held-out expert evaluation and production safeguards exist.

## Reproduce

From repository root:

```sh
python3 -m unittest discover -s tests -v
python3 -m ail advisor benchmark --workspace workspaces/advisor-benchmark
python3 -m ail org benchmark --documents 2400 --workspace workspaces/org-benchmark
python3 -m ail init --demo
python3 -m ail ingest
python3 -m ail benchmark
```

Use new, empty benchmark directories. The advisory benchmark consumes authored synthetic reference drafts, not live provider-generated answers. Its output labels simulated human confirmations and explicitly disclaims independent semantic evaluation. See [method](METHODOLOGY.md), [operator guide](docs/ADVISOR.md) and [onboarding](templates/ONBOARDING.md).
