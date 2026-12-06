"""Reproducible synthetic structural acceptance; not an LLM quality benchmark."""
from . import core

CASES = [
    ("historical completion", "completed libraries", "North", "2026-04-01", "evidence", [7]),
    ("current conflict", "completed libraries", "North", None, "conflict", [11, 12]),
    ("scope isolation", "completed libraries", "South", None, "evidence", [18]),
    ("ambiguous scope", "completed libraries", None, None, "clarify", [11, 12, 18]),
    ("bilingual retrieval", "gasto ejecutado", "North", None, "evidence", [70000]),
    ("undated statement", "undelivered kiosks", "North", None, "review", []),
    ("attribution", "supplier risk", "North", None, "qualified", ["supplier delay"]),
    ("unreviewed source", "accessibility inspection", None, None, "review", []),
    ("missing evidence", "earthquake insurance premiums", "North", None, "gap", []),
    ("historical baseline", "baseline target", "North", "2026-06-30", "evidence", [20]),
    ("revised baseline", "baseline target", "North", None, "evidence", [16]),
    ("before records", "spent budget", "North", "2025-01-01", "gap", []),
]


def benchmark(path):
    _, docs, _ = core.build(path)
    results = []
    raw_hits = 0
    curated_hits = 0
    denominator = 0
    for name, q, s, cutoff, expected, values in CASES:
        packet = core.query(path, q, s, cutoff)
        active = [f for g in packet["groups"] for f in g["active"]]
        observed = sorted([f["value"] for f in active], key=str)
        passed = packet["state"] == expected and observed == sorted(values, key=str)
        results.append({"case": name, "expected": expected, "actual": packet["state"], "values": observed, "passed": passed})
        # For cases with active gold evidence, compare top-1 raw lexical source locator
        # against the source-bound packet's coverage of all expected active records.
        # Gold locators are frozen explicitly below rather than extracted from output.
        gold_by_name = {
            "historical completion": {("02-progress-march.md", 3)},
            "current conflict": {("03-progress-june.md", 3), ("04-audit.md", 3)},
            "scope isolation": {("05-south.md", 3)},
            "ambiguous scope": {("03-progress-june.md", 3), ("04-audit.md", 3), ("05-south.md", 3)},
            "bilingual retrieval": {("03-progress-june.md", 4)},
            "attribution": {("03-progress-june.md", 5)},
            "historical baseline": {("01-plan.md", 3)},
            "revised baseline": {("07-plan-revision.md", 3)},
        }
        gold = gold_by_name.get(name)
        if gold:
            denominator += len(gold)
            raw = {(x["source"], x["line_start"]) for x in core.rank_passages(docs, q, limit=1)}
            curated = {(x["source"], x["line_start"]) for x in active}
            raw_hits += len(gold & raw)
            curated_hits += len(gold & curated)
    passed = sum(r["passed"] for r in results)
    return {"passed": passed, "failed": len(results)-passed, "cases": results,
            "retrieval_comparison": {"gold_locators": denominator, "raw_top1_hits": raw_hits, "curated_active_hits": curated_hits,
                                     "limitation": "Synthetic, hand-curated lexical comparison; not a blind evaluation, raw-LLM or semantic quality comparison."}}
