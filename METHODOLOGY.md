# Methodology — Agentic Intelligence Layer

## Thesis

The model supplies probabilistic reasoning; the system supplies evidence, explicit uncertainty, constraints, repeatable work and continuity. Do not confuse retrieval with understanding, a plausible explanation with a supported observation, or a validated citation with semantic truth.

The unit of design is a professional outcome, not a prompt or a chat session. Start from a North Star, a decision to support, a scope and an acceptance definition. Keep domain knowledge independent of the model and let multiple providers use the same evidence interface.

## The seven-layer method

| Layer | Design practice | Minimal reference | Production extension (not included) |
| --- | --- | --- | --- |
| Knowledge | Archive authorized originals; inventory and checksum; record dates and ownership. | UTF-8 sources + catalog | PDF/OCR, versioned ingestion and permissions |
| Evidence | Promote reviewed claims with type, observation date, source revision and exact locator. Preserve conflicts and supersession. | JSONL records and validation | Claim entailment, signed review, richer temporal ontology |
| Context | Retrieve narrowly by scope and question; return gaps and competing claims, not synthesized certainty. | Lexical aliases and read-only MCP | Hybrid semantic retrieval, access-aware indexes |
| Analytical | Form hypotheses, compare evidence, distinguish observations from proposals and run deterministic arithmetic. | Scoped two-metric comparison, query packets, structured brief | Multi-workstream research and expert judgment |
| Execution | Turn a task into a bounded contract and an auditable draft artifact. | JSON task/draft and Markdown renderer | Tool policies, workflow engines, authorized delivery |
| Governance | Fail closed on malformed, stale, mutated or incompatible evidence; require human approval of meaning and authority. | Schema, source-hash and replay checks | Independent verifier, identity, secure isolation, release approvals |
| Learning | Store reviewed revisions, compare benchmarks, log decisions and repeat tests after corrections. | Explicit supersession, regression suite, review workflow | Drift monitoring, holdouts, audited knowledge maintenance |

## The advisory layer: design the work, not just the memory

The v0.3 reference implements a configurable advisory workflow on the organization-wide corpus. A Project Profile captures context, North Star, roles, constraints, and acceptance. A **Decision Map** connects each recurring decision to its human owner, success criteria, required evidence lanes, analytical playbook and deliverable. A bounded work contract freezes the approved profile, principal, current indexed knowledge and source passages. The agent develops findings, competing hypotheses, alternatives, risks, an evidence-bound recommendation and proposed next steps. Structural gates validate references, known conflicts, gap reporting and draft schema; independent reviewers evaluate actual meaning and usefulness. Separate decisions and reviewed method lessons preserve continuity in future runs. A changed source snapshot requires a new contract rather than silently reusing a stale answer.

This is a methodology for making projects intelligible and decision work repeatable, not a claim that retrieval alone yields judgment. Begin with one decision and expand as evidence and feedback justify it. See [AIL-003](ADVISOR_CONTRACT.md) and the [advisor guide](docs/ADVISOR.md).

## Workflow

1. Define North Star, scope, excluded operations, decisions and acceptable evidence.
2. Ingest authorized, immutable versions of originals. Keep an inventory and record new source versions as new files rather than rewriting previously cited material.
3. Extract *candidate* claims. A human checks the original, exact quote, meaning, type, date, scope, unit and authority before promotion. Unknown dates remain unknown. A claim may describe a stated plan, not a realized outcome.
4. Make only scoped claims. If two active claims disagree and there is no justified explicit supersession, return both. A later observation does not automatically resolve a disagreement. Observation dates are not document registration dates, legal effective dates, or reconstruction of historical knowledge.
5. For analytical work, write a contract, inspect evidence and competing interpretations, calculate only on compatible inputs, label assumptions and draft recommendations as proposals.
6. Verify reproducible computations and exact source links. Escalate ambiguity, conflicts and unsupported claims. A human reviewer must assess semantics, sufficiency, authority and release permissions; the model must not grant itself authority.
7. Capture changes as new observations; preserve previous facts, sources, decisions and evidence. Convert regressions to tests. Re-run acceptance on each update. Keep independent holdouts separate from cases used during development.

## Maturity model

This is a proposed practical rubric, not a standardized industry accreditation. Levels are cumulative and should be awarded on work samples, not feature counts.

| Level | Capability | Acceptance evidence |
| --- | --- | --- |
| 1 — Digital Memory | Authorized, organized domain sources and North Star. | Fresh workspace, inventory, reproducible source identity. |
| 2 — Second Brain | Relevant information retrieved across sessions. | New-clone queries and missing information explicitly reported. |
| 3 — Evidence Intelligence | Source-bound, time-aware and scoped claims with visible uncertainty. | Source/quote mutation tests, conflict, scope, attribution, date and holdout evaluation. |
| 4 — Analytical Partner | Can deliver useful diagnostic, scenario and decision drafts. | Reproducible calculations, explicit task contracts, complete source-bound work, blind independent expert assessment on representative tasks. |
| 5 — Operational Intelligence | Supports authorized decisions, plans, state, follow-up and ongoing delivery. | Level 4 plus operational ownership and approvals, monitored continuity, recovery, independent evaluation of real outcomes and data/security governance. |

This project is a starter: it implements structural controls through Level 3 and one narrow Level 4 workstream. Neither independent Level 3 holdouts nor full Level 4/5 certification have been established. Establish domain-specific acceptance before relying on outputs.

## Design trade-offs

- Prefer deterministic code for checks, arithmetic, provenance and state; use agents for interpretation, drafting and candidate extraction.
- Few mandatory instructions; put specialized detail behind task-specific documentation. Favor enforcement over prose, but recognize that this reference cannot constrain behavior outside its executable interfaces.
- Keep deployment and storage choices replaceable. The starter uses files and standard Python; don't introduce vector databases, multi-agent orchestration or elaborate frameworks until the scale and quality requirements justify them.
- A restrictive gate can reject legitimate evidence; preserve an explicit review path rather than silently relaxing the gate.
- Use separate domain scopes, private workspaces, small, task-specific context and read-only tools by default.

## Learning record

Use a private decision record with date, scope, question, evidence IDs, alternatives, assumptions, chosen decision, authorized owner, follow-up and review status. An agent suggestion is never a confirmed decision. Capture failed queries and unsupported assertions as new test cases, without copying confidential examples into the public starter.

## Organization-wide design (AIL-002)

The unit of accumulation is the organization, not the notebook. Keep one indexed corpus with source identity, document versions, area/permission metadata, exact locators, entity filters and reviewed high-value claims. Index new documents before curating them; human review progressively promotes only important facts. An agent can query across areas with bounded source packets, inspect whole documents through paging and use a claim register for conflicts, dates and revisions.

The organizational reference uses local SQLite FTS5 with incremental parsing, original archives, a metadata catalog, policy-filtered reads and a fixed-principal read-only MCP adapter. It does not claim authenticated enterprise security or superior general semantic quality. The [AIL-002 contract](ORG_CONTRACT.md) and [organization guide](docs/ORGANIZATION.md) define the scale gate, operational workflow and boundaries.
