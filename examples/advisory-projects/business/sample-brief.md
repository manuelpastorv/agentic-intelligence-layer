# Commercialization decision brief

**DRAFT — structurally accepted, not semantically verified or approved.**

**Project:** Fictional Cedar product launch
**Question:** Should Cedar broaden acquisition now or run a focused retention and unit-economics experiment?
**Decision owner:** Founder

## Executive findings
- F1: The pilot recorded 60 signups, 18 active after 30 days and 6 paying subscriptions. (observation; E001)
- F2: Finance estimates six months of runway and a 40-credit acquisition cost on a ten-signup test. (statement; E002)
- F3: The product team reports onboarding friction and manual support. (statement; E003)

## Evidence and uncertainty
- **F1 — observation**: The pilot recorded 60 signups, 18 active after 30 days and 6 paying subscriptions. | evidence: E001 | counter: none supplied | uncertainty: Small cohort; inconsistent acquisition-source tracking; not causal evidence.
- **F2 — statement**: Finance estimates six months of runway and a 40-credit acquisition cost on a ten-signup test. | evidence: E002 | counter: none supplied | uncertainty: Directional estimates only; verified contribution margin is missing.
- **F3 — statement**: The product team reports onboarding friction and manual support. | evidence: E003 | counter: none supplied | uncertainty: No controlled activation test yet; impact on retention is a hypothesis.

## Hypotheses
- H1: Onboarding friction may suppress meaningful activation and paying conversion.; support F1, F3; counter none supplied; test: Instrument onboarding and compare a focused assisted cohort with a revised self-serve flow.

## Options and decision criteria

### O1 — Focused cohort and economics experiment
Test onboarding, track channels and calculate verified contribution margin before increasing spend.
- retention: **favorable** — Directly investigates activation and repeat use. (F1, F3)
- cash: **mixed** — Bounds experimentation but margin remains unknown. (F2)
- speed: **favorable** — A short cohort test supplies missing metrics. (F1, F3)

### O2 — Broad acquisition campaign
Expand volume before validating cohort economics.
- retention: **unfavorable** — Can add signups without fixing activation friction. (F1, F3)
- cash: **unfavorable** — Runway and acquisition figures are estimates; verified margin absent. (F2)
- speed: **mixed** — Acquisition signals arrive quickly but interpretation may be weak. (F1)

## Risks
- R1: Scaling a weak cohort before verifying retention and contribution economics (high likelihood / high impact; qualitative); mitigate: Keep experiment spend capped and validate contribution margin.
- R2: A focused test may not generalize to broad market channels (medium likelihood / medium impact; qualitative); mitigate: Track channel and cohort; avoid extrapolating the pilot.

## Recommendation
**conditional** — O1: Propose a bounded learning experiment, not broad marketing. Confirm the contribution-margin definition and an authorized budget before spending.

Trade-offs:
- Slower acquisition growth in exchange for better evidence of retention and economics.
- A small cohort improves diagnostic clarity but may not generalize.

Conditions:
- Establish verified contribution margin and authorized experiment budget.
- Define cohort tracking and a stop/review criterion before launch.

## Gaps and next steps
- margin: What is the verified contribution margin per paying subscription?; next: Finance validates revenue, variable support and acquisition cost data by cohort.
- Proposed: Instrument the onboarding cohort and channel tagging. | owner role: Product and growth | timing: Proposed next sprint | dependency: Owner approval
- Proposed: Produce verified unit economics. | owner role: Finance | timing: Before marketing expansion | dependency: Cost and revenue ledger

## Source index
- E001: sales/pilot.md — line:1-2, revision 1, SHA-256 c0c464cd7624… ; unreviewed source passage.
- E002: finance/runway.md — line:1-3, revision 1, SHA-256 6beec489f1c1… ; unreviewed source passage.
- E003: product/support.md — line:1-2, revision 1, SHA-256 7f3f97939b51… ; unreviewed source passage.

**Human decision required.** No external action has been taken.
