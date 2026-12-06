# Case study: Orchard Services — fictional library rollout

Orchard Services is an invented community-library program with North and South branches. All seven documents and twelve claim records are synthetic. No client materials were used.

## Assignment

An analyst must assess the North branch's financial position and completion evidence for an internal review, without claiming unverifiable progress or prescribing an approved intervention.

| Question | Expected output |
| --- | --- |
| How many libraries were completed in North as of 1 April? | 7, dated March 15; later sources excluded. |
| How many are recorded in the latest North progress reports? | Conflict: 12 in the delivery report vs 11 in the site register; March's 7 is historical. |
| How many in South? | 18; isolated from North. |
| What's the approved budget and recorded spending? | 100,000 vs 70,000 credits; difference −30,000, −30%. Not proof of budget or schedule performance. |
| Can we calculate North's completion variance? | Blocked because active completion measures disagree. |
| Has the accessibility inspection passed? | Review / gap: no result recorded. |
| Is the supplier delay established? | Qualified: the delivery team reports a delay; no independent proof. |
| Is the baseline 20 or 16? | 20 before July 15; explicit schedule revision changes target to 16. |

## Reproduce

```sh
python3 -m ail init --demo
python3 -m ail ingest
python3 -m ail query "completed libraries" --scope North --as-of 2026-04-01
python3 -m ail query "completed libraries" --scope North
python3 -m ail brief "spent budget" --scope North --baseline approved_budget --actual spent_budget --output workspace/deliverables/budget.json
python3 -m ail verify workspace/deliverables/budget.json
python3 -m ail render workspace/deliverables/budget.json
python3 -m ail brief "completed libraries" --scope North --baseline planned_libraries --actual completed_libraries --output workspace/deliverables/delivery.json
python3 -m ail render workspace/deliverables/delivery.json
python3 -m ail benchmark
```

The proposed next step is to reconcile the site register and delivery report before calculating a physical variance. Review the budget against a time-phased plan before concluding anything about performance. The agent's brief is a structurally replayable candidate, never an approved decision. See the [evaluation protocol](../../evaluations/README.md).
