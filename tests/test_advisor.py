"""Adversarial local workflow tests: no private data or model required."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from ail import advisor, advisor_eval, org
from ail.core import LayerError


class AdvisorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/"project"

    def setup_case(self,name="public-policy"):
        self.demo=advisor_eval.demo(self.root,name)
        self.run=self.demo["run_id"];self.sub=self.demo["submission_id"]
        self.draft=advisor_eval.materialize(self.root,name,self.run)
        self.profile=advisor.load_profile(self.root)
        self.decision=self.profile["decisions"][0]["id"]

    def test_blank_profile_cannot_activate(self):
        advisor.initialize(self.root)
        with self.assertRaises(LayerError):
            advisor.activate(self.root,True)
        with self.assertRaises(LayerError):
            advisor.initialize(self.root,True)

    def test_attach_preserves_corpus(self):
        org.init(self.root)
        p=self.root/"inbox/general/source.md";p.write_text("local evidence")
        org.sync(self.root)
        before=org.document(self.root,"owner","general/source.md")
        advisor.initialize(self.root,True)
        self.assertEqual(before,org.document(self.root,"owner","general/source.md"))

    def test_confirmation_required_for_activation(self):
        advisor_eval.fixture(self.root,"research")
        with self.assertRaises(LayerError):
            advisor.activate(self.root)

    def test_changed_profile_requires_review_and_new_run(self):
        self.setup_case()
        self.profile["north_star"]="Updated goal"
        p=self.root/"advisor/profile.json";p.write_text(json.dumps(self.profile))
        with self.assertRaises(LayerError):
            advisor.prepare(self.root,"owner",self.decision)
        advisor.activate(self.root,True)
        with self.assertRaises(LayerError):
            advisor.context(self.root,"owner",self.run)

    def test_changed_policy_requires_review(self):
        self.setup_case()
        p=self.root/"organization.json";policy=org.policy(self.root)
        policy["document_permissions"]["finance/budget.md"]=["blocked"]
        p.write_text(json.dumps(policy))
        with self.assertRaises(LayerError):
            advisor.prepare(self.root,"owner",self.decision)
        advisor.activate(self.root,True)
        with self.assertRaises(LayerError):
            advisor.context(self.root,"owner",self.run)
        fresh=advisor.prepare(self.root,"owner",self.decision)
        packet=advisor.context(self.root,"owner",fresh["run_id"])["context"]
        self.assertIn("budget",fresh["critical_gaps"])
        self.assertFalse(any(h["path"]=="finance/budget.md" for h in packet["evidence"].values()))

    def test_context_integrity(self):
        self.setup_case()
        p=self.root/"advisor/runs"/self.run/"context.json"
        obj=advisor.read(p);obj["warnings"].append("tampering");p.write_text(json.dumps(obj))
        with self.assertRaises(LayerError):
            advisor.context(self.root,"owner",self.run)

    def test_submission_integrity(self):
        self.setup_case()
        p=self.root/"advisor/runs"/self.run/"attempts"/(self.sub+".json")
        obj=advisor.read(p);obj["draft"]["findings"][0]["claim"]="tampered";p.write_text(json.dumps(obj))
        with self.assertRaises(LayerError):
            advisor.render(self.root,"owner",self.run,self.sub)

    def test_unknown_evidence_rejected_append_only(self):
        self.setup_case()
        bad=copy.deepcopy(self.draft);bad["findings"][0]["refs"]=["E999"]
        first=advisor.submit(self.root,"owner",self.run,bad)
        second=advisor.submit(self.root,"owner",self.run,bad)
        self.assertEqual(first["state"],"rejected")
        self.assertEqual(second["state"],"rejected")
        self.assertNotEqual(first["submission_id"],second["submission_id"])
        self.assertEqual(len(list((self.root/"advisor/runs"/self.run/"attempts").glob("*.json"))),3)

    def test_missing_comparison_rejected(self):
        self.setup_case()
        self.draft["options"][0]["criteria"].pop()
        self.assertEqual(advisor.submit(self.root,"owner",self.run,self.draft)["state"],"rejected")

    def test_missing_conflict_rejected(self):
        self.setup_case()
        self.draft["gaps"]=[]
        self.assertEqual(advisor.submit(self.root,"owner",self.run,self.draft)["state"],"rejected")

    def test_conditional_gate(self):
        self.setup_case("business")
        with self.assertRaises(LayerError):
            advisor.record_decision(self.root,"owner",self.run,self.sub,self.profile["decisions"][0]["owner"],"selected","O1","Synthetic assertion",True)

    def test_proposed_with_conditions_rejected(self):
        self.setup_case("research")
        self.draft["recommendation"]["conditions"]=["Approval not available"]
        self.assertEqual(advisor.submit(self.root,"owner",self.run,self.draft)["state"],"rejected")

    def test_reviewed_feedback_gate(self):
        self.setup_case()
        with self.assertRaises(LayerError):
            advisor.feedback(self.root,"owner",self.run,self.sub,"General lesson")
        self.assertEqual(len(list((self.root/"advisor/feedback").glob("*.json"))),0)

    def test_stale_and_no_change_sync(self):
        self.setup_case()
        org.sync(self.root)
        self.assertEqual(advisor.status(self.root,"owner")["runs"][0]["state"],"ready")
        p=self.root/"inbox/delivery/progress.md"
        p.write_text(p.read_text()+"\nNew evidence.")
        org.sync(self.root)
        self.assertEqual(advisor.status(self.root,"owner")["runs"][0]["state"],"stale")
        with self.assertRaises(LayerError):
            advisor.submit(self.root,"owner",self.run,self.draft)

    def test_profile_principal_and_cross_principal(self):
        self.setup_case()
        with self.assertRaises(LayerError):
            advisor.prepare(self.root,"limited",self.decision)
        with self.assertRaises(LayerError):
            advisor.context(self.root,"limited",self.run)

    def test_demo_research_not_real_review(self):
        self.setup_case("research")
        self.assertEqual(self.demo["metrics"]["recommendation_status"],"proposed")
        self.assertIn("not an LLM output",self.demo["notice"])
        self.assertIn("not semantically verified",advisor.render(self.root,"owner",self.run,self.sub))

    def test_full_acceptance(self):
        r=advisor_eval.benchmark(Path(self.tmp.name)/"benchmark")
        self.assertEqual(r["failed"],0)
        self.assertEqual(r["passed"],64)
        self.assertFalse(r["independent_semantic_review_performed"])
        self.assertEqual(r["scale_integration"]["recovered_metric_passages"],5)


if __name__=="__main__":
    unittest.main()
