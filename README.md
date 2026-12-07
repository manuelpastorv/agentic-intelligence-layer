# Agentic Intelligence Layer

[![Reference acceptance](https://github.com/manuelpastorv/agentic-intelligence-layer/actions/workflows/ci.yml/badge.svg)](https://github.com/manuelpastorv/agentic-intelligence-layer/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**Beyond AI as a second brain: build an AI-native intelligence layer for your projects.**

A second brain helps you remember. An intelligence layer helps you investigate, analyze and decide, with evidence you can check and clear limits on what the AI is allowed to conclude.

This repository is an open, model-independent methodology and a runnable local reference. You define your project's North Star, the decisions that matter, the evidence each decision needs and who has authority. Your coding agent (Claude Code, Codex or any agent with a shell) works from a bounded, source-bound task contract and returns a structured decision draft. It never returns a decision on its own.

Built for consultants, researchers, public-program managers, founders and delivery teams.

## Quick start

Requires Python 3.10+ and Git. No dependencies, database, embedding model, API key or network access at runtime.

```sh
git clone https://github.com/manuelpastorv/agentic-intelligence-layer.git
cd agentic-intelligence-layer
python3 -m ail advisor demo --example public-policy --workspace workspaces/demo-policy
```

The demo builds a private workspace from a fictional public program, prepares a decision and prints the path of the resulting brief. Two sources disagree on completed shelters (11 vs. 12), so the brief recommends a **conditional** recovery plan and asks to reconcile the figures first instead of picking one.

## Why it is different

- **Every claim is traceable.** Material findings cite a versioned source passage with date, locator and SHA-256.
- **Conflicts stay visible.** When sources disagree, both remain on the record; nothing picks a convenient number.
- **Gaps change the answer.** Missing required evidence forces a conditional or deferred recommendation.
- **Drafts are checked, not trusted.** Invented citations, tampered evidence or a draft that marks itself "approved" are rejected.
- **Humans decide.** Activation, assessment and the final decision are separate, explicit human steps, recorded apart from what the AI proposed.
- **Knowledge accumulates.** One corpus across departments, with versioned originals, incremental sync and access filters applied before results reach the agent.

## How it works

```mermaid
flowchart TD
    S[1. Knowledge: authorized originals] --> E[2. Evidence: structured claims and provenance]
    E --> C[3. Context: scoped, dated evidence packets]
    C --> A[4. Analysis: hypotheses, options, calculations]
    A --> X[5. Execution: task contract and draft]
    X --> G{6. Governance: citation, replay and policy checks}
    G -- reject --> A
    G -- structurally accepted --> H[Human review and decision]
    H --> L[7. Learning: reviewed lessons and regression tests]
    L --> E
```

The advisory loop in practice:

**project profile → indexed knowledge → Decision Map → task contract → agent analysis → evidence verification → human review and decision → reviewed learning**

## Three ways to use it

### 1. Project advisor (v0.3)

Configure an advisor around your own project. Open the repository in your coding agent and paste the [onboarding prompt](templates/ONBOARDING.md); it guides you through seven questions to shape the project profile, Decision Map and analytical playbooks.

```sh
python3 -m ail advisor init --workspace workspaces/my-project
python3 -m ail advisor onboarding
# Add authorized documents under inbox/<area>/, then:
python3 -m ail org sync --workspace workspaces/my-project
# Only after the owner has reviewed profile and policy:
python3 -m ail advisor activate --workspace workspaces/my-project --reviewed
```

Then `prepare` a decision, give the agent its `context`, and `submit` and `render` the draft. Full walkthrough: [docs/ADVISOR.md](docs/ADVISOR.md).

Three fictional worked cases show the difference between retrieval and decision support:

| Example | Decision | Reference result |
| --- | --- | --- |
| [Public policy](examples/advisory-projects/public-policy/sample-brief.md) | Recover program delivery | Conditional: 11 vs. 12 completed shelters, reconcile before relying on either |
| [Business](examples/advisory-projects/business/sample-brief.md) | Select a launch strategy | Conditional: verified margin is missing |
| [Research](examples/advisory-projects/research/sample-brief.md) | Choose a study design | Plan a controlled study; no causal claim or recruitment approval |

These briefs come from pre-authored synthetic drafts validated offline. They are not live LLM answers or expert-reviewed recommendations.

### 2. Organization-wide intelligence (v0.2)

One indexed corpus across departments, queried with access filters.

```sh
python3 -m ail org demo --documents 2400 --workspace workspaces/demo-company
python3 -m ail org sync --workspace workspaces/demo-company
python3 -m ail org query "ORION-043" --workspace workspaces/demo-company \
  --principal analyst --area finance --area delivery --area procurement
```

Supports text, Markdown, CSV, JSON, DOCX and PPTX, plus optional text PDF and XLSX. Unchanged files are not re-extracted, original versions are archived and reviewed claims keep cross-area conflicts. An existing organization workspace can host an advisor with `advisor init --attach`. Guide: [docs/ORGANIZATION.md](docs/ORGANIZATION.md).

### 3. Single engagement (v0.1)

The smallest version: a reviewed fact register over a folder of Markdown sources.

```sh
python3 -m ail init --demo
python3 -m ail ingest
python3 -m ail query "completed libraries" --scope North
python3 -m ail brief "spent budget" --scope North --baseline approved_budget \
  --actual spent_budget --output workspace/deliverables/budget.json
python3 -m ail verify workspace/deliverables/budget.json
```

The query returns a conflict (11 vs. 12 libraries) and keeps the older figure of 7 as history. The brief calculates a −30,000 credit (−30%) variance without inferring causes, and the verifier recomputes it from current sources, so editing the result or the evidence invalidates it. Guide: [docs/ONBOARDING.md](docs/ONBOARDING.md) · [Case study](examples/synthetic-engagement/CASE_STUDY.md).

## Tested results

All results come from synthetic data and run in CI on Python 3.10 and 3.13.

| Check | Result |
| --- | --- |
| Unit and integration tests | 63 passing |
| Advisor acceptance (three domains + 2,400-document integration) | 64/64 |
| Organization scale, 2,400 documents / 10,873 passages | 35/35 · 8.00 ms median retrieval |
| Organization scale, 12,000 documents / 56,171 passages | 35/35 · 28.71 ms median retrieval |
| Exact metric passages recovered, ten cross-department questions | 50/50 at both scales |

Timings measure retrieval only, not LLM answers, and depend on hardware. Reproduce everything from a clean clone:

```sh
python3 -m unittest discover -s tests -v
python3 -m ail benchmark
python3 -m ail org benchmark --documents 2400 --workspace workspaces/bench-org
python3 -m ail advisor benchmark --workspace workspaces/bench-advisor
```

Receipts: [advisor](evaluations/ADVISOR_RECEIPT.md) · [organization](evaluations/ORGANIZATION_RECEIPT.md) · [engagement](evaluations/EXECUTION_RECEIPT.md) · [evaluation protocol](evaluations/README.md).

## Limits

- **Structure, not truth.** The gates check structure, citations and replay. They do not prove that a conclusion is correct. Real-world quality and cross-model performance still need independent evaluation ([protocol](evaluations/README.md)).
- **Not a reasoning model.** The analysis comes from your agent. Retrieval is lexical with aliases and exact entity filters.
- **Not enterprise security.** Access filtering is local reference behavior, not authenticated multi-user isolation. There are no native SaaS connectors, OCR or source-ACL sync.
- **Sources are untrusted data.** The layer treats document text as data, but it cannot stop a separate model from following instructions hidden in a source.
- **Keep real material private.** Workspaces are git-ignored by default. That is a convenience, not a security boundary.

Maturity is assessed with the [rubric in the methodology](METHODOLOGY.md#maturity-model), not by feature count. The reference shows Level 1–3 capabilities and a limited Level 4 workflow.

## Repository map

| Path | Contents |
| --- | --- |
| [`ail/`](ail) | CLI and library: engagement (`core.py`), organization (`org*.py`), advisor (`advisor*.py`), read-only MCP adapters |
| [`templates/`](templates) | Onboarding prompt, project profile, draft and assessment templates |
| [`examples/`](examples) | Fictional advisory projects and the synthetic engagement |
| [`docs/`](docs) | Guides for the [advisor](docs/ADVISOR.md), [organization](docs/ORGANIZATION.md), [onboarding](docs/ONBOARDING.md) and [MCP](docs/MCP.md) |
| [`evaluations/`](evaluations) | Benchmarks, receipts and the independent evaluation protocol |
| [`METHODOLOGY.md`](METHODOLOGY.md) | The seven-layer method and maturity model |
| [`CONTRACT.md`](CONTRACT.md) · [`ORG_CONTRACT.md`](ORG_CONTRACT.md) · [`ADVISOR_CONTRACT.md`](ADVISOR_CONTRACT.md) | Acceptance criteria for each release |
| [`AGENTS.md`](AGENTS.md) · [`CLAUDE.md`](CLAUDE.md) | Operating protocol for coding agents |

## Contributing

Issues and pull requests are welcome. Contributions should include reproducible evidence and tests, and must not weaken an acceptance gate to make a test pass.

The public reference contains only original synthetic content. Real implementations, client materials and domain knowledge stay private.

## License

[MIT](LICENSE) © 2026 Manuel Pastor
