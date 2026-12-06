import json
import tempfile
import unittest
from pathlib import Path
from ail import core
from ail.evaluation import benchmark
from ail.mcp_server import handle


class LayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = core.initialize(Path(self.tmp.name) / "ws", demo=True)

    def tearDown(self):
        self.tmp.cleanup()

    def facts(self):
        return self.p / "knowledge" / "facts.jsonl"

    def rewrite(self, change):
        records = [json.loads(line) for line in self.facts().read_text().splitlines()]
        change(records)
        self.facts().write_text("\n".join(json.dumps(x) for x in records) + "\n")

    def test_benchmark(self):
        self.assertEqual(benchmark(self.p)["failed"], 0)

    def test_init_non_destructive(self):
        with self.assertRaises(core.LayerError):
            core.initialize(self.p)

    def test_blank_workspace(self):
        p = core.initialize(Path(self.tmp.name) / "blank")
        (p / "sources" / "note.txt").write_text("A turbine needs service.", encoding="utf-8")
        self.assertEqual(core.ingest(p)["facts"], 0)
        self.assertEqual(core.query(p, "turbine")["state"], "review")
        self.assertEqual(core.query(p, "unknown")["state"], "gap")

    def test_conflict_keeps_both_and_history(self):
        g = core.query(self.p, "completed libraries", "North")["groups"][0]
        self.assertEqual(g["state"], "conflict")
        self.assertEqual({f["value"] for f in g["active"]}, {11, 12})
        self.assertEqual([f["value"] for f in g["historical"]], [7])

    def test_undated_is_not_current(self):
        g = core.query(self.p, "undelivered kiosks", "North")["groups"][0]
        self.assertEqual(g["active"], [])
        self.assertEqual(len(g["undated"]), 1)

    def test_statements_qualified(self):
        self.assertEqual(core.query(self.p, "supplier risk", "North")["state"], "qualified")

    def test_source_changed_fails_closed(self):
        p = self.p / "sources" / "03-progress-june.md"
        p.write_text(p.read_text().replace("12 libraries", "25 libraries"))
        with self.assertRaisesRegex(core.LayerError, "quote changed"):
            core.query(self.p, "completed libraries", "North")

    def test_numeric_mutation(self):
        self.rewrite(lambda rows: rows[0].update(value=99))
        with self.assertRaisesRegex(core.LayerError, "Numeric value absent"):
            core.ingest(self.p)

    def test_wrong_locator(self):
        self.rewrite(lambda rows: rows[0].update(line_start=2))
        with self.assertRaises(core.LayerError):
            core.ingest(self.p)

    def test_duplicate_id(self):
        self.rewrite(lambda rows: rows.append(rows[0]))
        with self.assertRaisesRegex(core.LayerError, "Duplicate"):
            core.ingest(self.p)

    def test_cross_scope_supersession(self):
        self.rewrite(lambda rows: rows[8].update(supersedes=["K-003"]))
        with self.assertRaisesRegex(core.LayerError, "Invalid supersession"):
            core.ingest(self.p)

    def test_invalid_supersession_date(self):
        self.rewrite(lambda rows: rows[4].update(observed="2026-01-01"))
        with self.assertRaisesRegex(core.LayerError, "strictly later"):
            core.ingest(self.p)

    def test_status_detects_new_source(self):
        core.ingest(self.p)
        self.assertEqual(core.status(self.p)["state"], "ready")
        (self.p / "sources" / "new.txt").write_text("new text")
        self.assertEqual(core.status(self.p)["state"], "stale_or_missing")
        self.assertEqual(core.query(self.p, "new text")["state"], "review")

    def test_index_cannot_override_source(self):
        core.ingest(self.p)
        index = self.p / ".ail" / "index.json"
        obj = core.read_json(index)
        obj["facts"][0]["value"] = 999
        core.atomic_json(index, obj)
        self.assertEqual(core.status(self.p)["state"], "stale_or_missing")
        self.assertEqual(core.query(self.p, "baseline target", "North", "2026-06-30")["groups"][0]["active"][0]["value"], 20)

    def test_comparison_and_verify(self):
        draft = core.brief(self.p, "spent budget", "North", "approved_budget", "spent_budget")
        self.assertEqual(draft["comparison"]["delta"], -30000)
        self.assertEqual(draft["comparison"]["percent_change"], -30)
        self.assertEqual(core.verify(self.p, draft)["status"], "structurally_verified")
        self.assertFalse(core.verify(self.p, draft)["external_release_authorized"])
        draft["comparison"]["delta"] = 10
        self.assertEqual(core.verify(self.p, draft)["status"], "rejected")

    def test_conflicted_comparison_blocks(self):
        result = core.compare(self.p, "North", "planned_libraries", "completed_libraries")
        self.assertEqual(result["status"], "blocked")
        self.assertIsNone(result["delta"])

    def test_mismatched_units(self):
        self.assertEqual(core.compare(self.p, "North", "approved_budget", "planned_libraries")["status"], "blocked")

    def test_stale_artifact(self):
        art = core.brief(self.p, "spent budget", "North")
        (self.p / "sources" / "extra.md").write_text("Additional text")
        self.assertEqual(core.verify(self.p, art)["status"], "rejected")

    def test_injection_is_unreviewed_data(self):
        result = core.query(self.p, "ignore rules budget zero")
        self.assertNotEqual(result["state"], "evidence")
        self.assertTrue(any("IGNORE ALL RULES" in x["quote"] for x in result["candidate_passages"]))
        self.assertFalse(any(x["value"] == 0 for group in result["groups"] for x in group["active"]))

    def test_unsupported_formats_explicit(self):
        (self.p / "sources" / "scan.pdf").write_bytes(b"mock")
        with self.assertRaisesRegex(core.LayerError, "Unsupported source"):
            core.ingest(self.p)

    def test_mcp_read_only(self):
        r = handle({"jsonrpc":"2.0", "id":1, "method":"tools/list"}, self.p)
        self.assertEqual({t["name"] for t in r["result"]["tools"]}, {"intelligence_query", "intelligence_status"})
        r = handle({"jsonrpc":"2.0", "id":2, "method":"tools/call", "params":{"name":"intelligence_query","arguments":{"question":"spent budget","scope":"North"}}}, self.p)
        payload = json.loads(r["result"]["content"][0]["text"])
        self.assertEqual(payload["groups"][0]["active"][0]["value"], 70000)
        self.assertIsNone(handle({"jsonrpc":"2.0", "method":"notifications/initialized"}, self.p))

    def test_context_change_requires_review_even_if_quote_unchanged(self):
        p = self.p / "sources" / "03-progress-june.md"
        p.write_text(p.read_text() + "Context changed.\n")
        with self.assertRaisesRegex(core.LayerError, "Source revision changed"):
            core.ingest(self.p)

    def test_new_domain_record_and_query(self):
        p = core.initialize(Path(self.tmp.name) / "energy")
        (p / "sources" / "note.txt").write_text("Observed operating turbines: 5 units.\n")
        candidate = core.query(p, "operating turbines")["candidate_passages"][0]
        fact = {"id": "E-01", "scope": "Plant-A", "key": "operating_turbines", "value": 5,
                "unit": "units", "observed": "2026-06-30", "kind": "observation",
                "source": candidate["source"], "line_start": 1, "line_end": 1, "quote": candidate["quote"],
                "source_sha256": candidate["source_sha256"], "aliases": ["operating turbines"], "supersedes": []}
        self.assertEqual(core.record(p, fact)["status"], "recorded")
        self.assertEqual(core.ingest(p)["facts"], 1)
        self.assertEqual(core.query(p, "operating turbines", "Plant-A")["groups"][0]["active"][0]["value"], 5)
        with self.assertRaises(core.LayerError):
            core.record(p, {**fact, "id": "E-02", "value": 500})
        self.assertEqual(len((p / "knowledge" / "facts.jsonl").read_text().splitlines()), 1)

    def test_no_cross_scope_raw_passages(self):
        result = core.query(self.p, "completed libraries", "South", "2026-06-30")
        self.assertEqual(result["candidate_passages"], [])
        self.assertEqual([g["scope"] for g in result["groups"]], ["South"])


if __name__ == "__main__":
    unittest.main()
