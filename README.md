# Agentic Intelligence Layer

**Beyond AI as a Second Brain — build an AI-native intelligence layer for your projects.**

**v0.3 introduces the configurable advisory workflow:** define what your project wants to achieve, which decisions matter, how to analyze them and who reviews them. Your agent works from a source-bound task contract and returns a structured decision draft, not an autonomous decision.

**v0.2 introduced organization-wide intelligence:** one indexed corpus across departments, versioned originals, incremental updates, evidence, reviewed claims, and access-filtered query packets for any connected agent. Tested with 2,400 and 12,000 fictional documents.

A model-independent, cloneable methodology and runnable local reference for turning your own professional documents into a source-bound intelligence layer. Built for consultants, researchers, managers, founders and delivery teams.

A second brain helps you remember; an intelligence layer helps you investigate, analyze, decide and prepare work with explicit evidence and acceptance boundaries.

[Quick start](#try-it-in-five-commands) · [Use your own documents](#build-your-own-layer) · [Methodology](METHODOLOGY.md) · [Contract](CONTRACT.md) · [Case study](examples/synthetic-engagement/CASE_STUDY.md) · [Evaluation](evaluations/README.md)

## Build your own advisor — start here

Clone the template, then use the [single onboarding prompt](templates/ONBOARDING.md) with your preferred local coding agent. The agent helps shape the editable project profile, Decision Map and analytical playbooks. You determine the North Star, outcomes, sources, criteria and authority. The same project context works across sessions and model providers that can access the CLI.

```sh
git clone https://github.com/manuelpastorv/agentic-intelligence-layer.git
cd agentic-intelligence-layer
python3 -m ail advisor demo --example public-policy --workspace workspaces/demo-policy
```

Three hypothetical worked cases illustrate the difference between retrieval and decision support:

| Example | Decision | Reference result |
| --- | --- | --- |
| [Policy/delivery](examples/advisory-projects/public-policy/sample-brief.md) | Recover program delivery | Conditional; 11 vs. 12 completed shelters, reconcile before reliance |
| [Business](examples/advisory-projects/business/sample-brief.md) | Select launch strategy | Conditional; missing verified margin |
| [Research](examples/advisory-projects/research/sample-brief.md) | Choose study design | Propose controlled-study planning, not a causal claim or recruitment approval |

These demos validate authored synthetic drafts offline; they are not live LLM answers or expert-reviewed recommendations. Each demo creates a private workspace and outputs the exact brief path. For your project:

```sh
python3 -m ail advisor init --workspace workspaces/my-project
python3 -m ail advisor onboarding
# Configure profile, sources and policy with your agent and explicit owner review.
python3 -m ail advisor benchmark --workspace workspaces/advisor-benchmark
```

The key loop: **project profile → indexed knowledge → Decision Map → task contract → agent analysis → evidence verification → human review/decision → reviewed learning**. Reuse the same organizational corpus by adding `--attach` when initializing the advisor. This is a starter for Codex, Claude Code or any agent with local CLI access, not a standalone reasoning model.

[Advisor guide](docs/ADVISOR.md) · [AIL-003 contract](ADVISOR_CONTRACT.md) · [Acceptance evidence](evaluations/ADVISOR_RECEIPT.md) · [Launch post draft](docs/LAUNCH_POST.md)

## Try organization-wide intelligence

```sh
git clone https://github.com/manuelpastorv/agentic-intelligence-layer.git
cd agentic-intelligence-layer
python3 -m ail org demo --documents 2400 --workspace workspaces/demo-company
python3 -m ail org sync --workspace workspaces/demo-company
python3 -m ail org query "ORION-043" --workspace workspaces/demo-company --principal analyst --area finance --area delivery --area procurement
python3 -m ail org catalog --workspace workspaces/demo-company --principal analyst --entity ORION-043
```

One query can span departments; one corpus keeps accumulating. No API key, no fixed notebook/source quota implemented. Original versions are archived, unchanged files are not re-extracted, access filters apply before result limits, and reviewed claims preserve cross-area conflicts. The model consumes compact source packets rather than an entire corpus.

| Tested synthetic scale | Documents | Passages | Acceptance | Median packet retrieval |
| --- | ---: | ---: | ---: | ---: |
| Organization reference | 2,400 | 10,873 | 35/35 | 8.00 ms |
| Scale stress | 12,000 | 56,171 | 35/35 | 28.71 ms |

Each scale test also recovered **50/50 exact metric passages** across ten multi-department questions, not just the matching filenames.

[Organization guide](docs/ORGANIZATION.md) · [Organization contract](ORG_CONTRACT.md) · [Reproducible scale evidence](evaluations/ORGANIZATION_RECEIPT.md)

To use your own organization, run `python3 -m ail org init --workspace workspaces/my-company`, configure areas and local principals in `organization.json`, then copy authorized documents into `inbox/<area>/` and sync. Text, CSV, JSON, DOCX, PPTX; optional text PDF and XLSX. Use the read-only organization MCP adapter with a fixed configured principal. Natural-language semantic analysis requires your agent; retrieval is lexical with exact entity filters and aliases. The cited timings measure retrieval, not LLM answers. Access filtering is local reference behavior and not authenticated enterprise security. Native SaaS connectors, OCR, source-ACL sync and production isolation are not included.

## Try it in five commands

Requires Python 3.10+ and Git. No dependencies, database service, embedding model, API key or network access at runtime.

```sh
git clone https://github.com/manuelpastorv/agentic-intelligence-layer.git
cd agentic-intelligence-layer
python3 -m ail init --demo
python3 -m ail ingest
python3 -m ail query "completed libraries" --scope North
```

You'll see a **conflict**: fictional North delivery sources disagree — 11 versus 12 completed libraries. The older observation of 7 stays visible as historical evidence. The layer doesn't pick a winner by guessing. Every record includes a date, type, source, exact line range, quote and SHA-256.

Then run a decision-support brief:

```sh
python3 -m ail brief "spent budget" --scope North --baseline approved_budget --actual spent_budget --output workspace/deliverables/budget.json
python3 -m ail verify workspace/deliverables/budget.json
python3 -m ail render workspace/deliverables/budget.json
python3 -m ail benchmark
python3 -m unittest discover -s tests -v
```

The fictional budget is 100,000 credits and recorded expenditure is 70,000. The draft calculates a difference of −30,000 (−30%). It does not infer underspending, causality or institutional approval. The verifier recomputes the entire structured draft from current sources; editing the result or changing the evidence invalidates it.

## Build your own layer

If you already ran the demo, use a different empty directory. Prefer a private repository or a local-only workspace for actual professional material.

```sh
python3 -m ail init --workspace workspaces/my-engagement
# Copy UTF-8 Markdown or text sources into workspaces/my-engagement/sources/
python3 -m ail ingest --workspace workspaces/my-engagement
python3 -m ail query "your search terms" --workspace workspaces/my-engagement
```

Open the repository in Codex or Claude Code with access to your local workspace. Give the agent one instruction:

> Initialize my Intelligence Layer in workspaces/my-engagement. Understand my context, define my North Star and exclusions, inventory my documents, identify candidate facts and knowledge gaps, and propose an evidence-grounded analytical environment. Do not promote facts without my review or publish my documents. Run the acceptance checks and explain remaining uncertainty.

[AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md) provide the workflow. The CLI also works independently of an agent. An initial, empty fact register can retrieve unreviewed passages but cannot claim verified facts: an agent can propose structured facts and a human reviews scope, meaning, dates, units and source authority. See [the onboarding and fact schema](docs/ONBOARDING.md) for a complete example.

The demo and default local workspaces are git-ignored. This is a convenience, not a security boundary; prevent accidental uploads, provider disclosures, and access to confidential documents. A git clone is optional if you use GitHub's template workflow. Keep your own material private.

## Seven layers

```mermaid
flowchart TD
    S[1. Knowledge: originals] --> E[2. Evidence: structured claims and provenance]
    E --> C[3. Context: scoped and dated evidence packets]
    C --> A[4. Analysis: interpretation and reproducible calculations]
    A --> X[5. Execution: task contract and draft artifact]
    X --> G{6. Governance: replay, source and policy checks}
    G -- reject --> A
    G -- structurally accepted --> H[Human review and authorized decision]
    H --> L[7. Learning: regression tests and reviewed revisions]
    L --> E
```

| Capability | Document memory | Basic retrieval | This reference's design |
| --- | --- | --- | --- |
| Recall sources | yes | yes | yes |
| Source-linked curated claims | optional | optional | yes |
| Explicit scope, dates, conflict and gaps | optional | optional | yes |
| Reproducible variance and controlled draft | optional | optional | yes |
| Semantic verification or permission to act | not implied | not implied | not implied |

The table compares architectural practices rather than claiming all other systems lack them.

## Architecture and use

- `ail/core.py`: source inventory, version-pinned fact register, scoped retrieval, task contract, calculation and replay verifier.
- `ail/__main__.py`: local CLI. The one-call query reads and validates current sources; no stale cached facts.
- `ail/mcp_server.py`: optional read-only stdio adapter. [Connection instructions](docs/MCP.md).
- `examples/synthetic-engagement/`: fictional sources, curated claims and public case study.
- `tests/`, `evaluations/`: deterministic gates and a rubric for independent model/human evaluation.
- `CONTRACT.md`: explicit acceptance criteria, status and release scope.

## Maturity and evidence

The reference demonstrates core Level 1–3 capabilities and a limited Level 4 analytical workflow. Level 4 quality and Level 5 operational authority need independent acceptance on real domain tasks. The [maturity rubric](METHODOLOGY.md#maturity-model) does not assign maturity based on feature counts.

The numbered examples and benchmarks measure structural behavior on synthetic records, not real-world accuracy or comparative LLM quality. The verifier shares the implementation of the draft generator; it is a deterministic replay check, not an independent semantic evaluator or security principal.

## Limits

The older engagement-mode commands below retain their original limits; organizational mode has its own [capability and security boundaries](docs/ORGANIZATION.md#7-what-makes-it-a-reference-not-a-deployed-enterprise-system).

Text/Markdown only; manually convert PDFs/scans while preserving originals and page mappings. Lightweight lexical retrieval uses aliases; it does not solve arbitrary semantics, multilingual translation, or large-corpus search. Scoped queries do not surface unscoped raw passages. Sources may contain adversarial text; the server treats them as data but cannot prevent a separate model from following it. No automatic extraction of true facts, external delivery, autonomous decisions, authentication, concurrent writes or production security guarantees. See [methodology](METHODOLOGY.md) and [evaluation](evaluations/README.md).

The public reference includes original synthetic content only. Real professional implementations, domain-specific knowledge, client materials and production optimization remain separate.

MIT-licensed starter. Contributions should include reproducible evidence and tests.
