# Research design decision brief

**DRAFT — structurally accepted, not semantically verified or approved.**

**Project:** Fictional Learning Study
**Question:** Should the research team make a causal effectiveness claim now or pursue a controlled follow-up design?
**Decision owner:** Research lead

## Executive findings
- F1: The descriptive pilot of 120 participants reports 8 percentage-point observed change in the intervention group and 3 in comparison. (observation; E001)
- F2: Assignment was nonrandom and participants self-selected; baseline and unmeasured confounding may affect comparisons. (observation; E002)
- F3: The data steward requires ethics review and documented consent before new recruitment or linkage; follow-up approval is not issued. (statement; E003)

## Evidence and uncertainty
- **F1 — observation**: The descriptive pilot of 120 participants reports 8 percentage-point observed change in the intervention group and 3 in comparison. | evidence: E001 | counter: none supplied | uncertainty: No adjusted estimates or intervals; differences are not causal effects.
- **F2 — observation**: Assignment was nonrandom and participants self-selected; baseline and unmeasured confounding may affect comparisons. | evidence: E002 | counter: none supplied | uncertainty: Magnitudes of confounding are unknown; controlled follow-up is not yet powered.
- **F3 — statement**: The data steward requires ethics review and documented consent before new recruitment or linkage; follow-up approval is not issued. | evidence: E003 | counter: none supplied | uncertainty: This is a stated requirement, not formal approval.

## Hypotheses
- H1: The intervention may contribute to the observed difference.; support F1; counter F2; test: Use appropriately powered controlled design and prespecified outcomes to evaluate this explanation.
- H2: Selection and baseline imbalance could produce some or all of the observed difference.; support F2; counter F1; test: Inspect baseline variables and compare credible adjusted and controlled estimates.

## Options and decision criteria

### O1 — Design a controlled follow-up
Prepare a protocol and power analysis, request ethics review and restrict existing report to descriptive evidence.
- validity: **favorable** — Explicitly addresses selection and confounding. (F2)
- feasibility: **mixed** — Design planning can begin but power and resources remain unresolved. (F1, F2)
- ethics: **favorable** — Separates planning from recruitment and preserves ethics gate. (F3)

### O2 — Claim causal effectiveness now
Interpret the difference in observed changes as causal without credible identification.
- validity: **unfavorable** — Nonrandom assignment prevents defensible causal claims. (F1, F2)
- feasibility: **mixed** — Descriptive reporting is possible but causal claim is unsupported. (F1)
- ethics: **mixed** — Existing evidence can be described, not extended without review. (F3)

## Risks
- R1: Overstating causal efficacy from nonrandom comparisons (high likelihood / high impact; qualitative); mitigate: Use descriptive language and register a defensible follow-up design.
- R2: Recruitment or linkage without ethics/consent approval (unknown likelihood / high impact; qualitative); mitigate: Do not start recruitment until required approvals are documented.

## Recommendation
**proposed** — O1: Recommend only the planning of a controlled follow-up and descriptive reporting. Do not claim causal effectiveness or begin recruitment; ethics approval and power analysis are separate future gates.

Trade-offs:
- A controlled study takes additional time and resources but is more credible.
- A descriptive report is actionable for planning while avoiding false certainty.

## Gaps and next steps
- Proposed: Draft protocol, prespecified outcomes and power analysis. | owner role: Research methods team | timing: Before formal study approval | dependency: Methods review
- Proposed: Request ethics review before recruitment or linkage. | owner role: Data steward | timing: Before any participant action | dependency: Documented consent and approval

## Source index
- E001: data/results.md — line:1-3, revision 1, SHA-256 1ce77ea388e8… ; unreviewed source passage.
- E002: methods/design.md — line:1-3, revision 1, SHA-256 e1115382b39d… ; unreviewed source passage.
- E003: governance/ethics.md — line:1-2, revision 1, SHA-256 0727665ac75a… ; unreviewed source passage.

**Human decision required.** No external action has been taken.
