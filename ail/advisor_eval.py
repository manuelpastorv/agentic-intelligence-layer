"""Reproducible *synthetic*, model-free advisory workflow acceptance."""
import copy
import shutil
import time
from pathlib import Path
from . import advisor, org
from .core import LayerError

EXPECTED = {"public-policy": ["progress"], "business": ["margin"], "research": []}


def example_dir(name):
    if name not in advisor.EXAMPLES:
        raise LayerError("Unknown synthetic example.")
    return Path(__file__).resolve().parents[1]/"examples"/"advisory-projects"/name


def fixture(path, name):
    source=example_dir(name)
    advisor.initialize(path)
    root=Path(path).resolve()
    for file in ("organization.json","metadata.json","profile.json"):
        shutil.copyfile(source/file,root/("advisor/profile.json" if file=="profile.json" else file))
    shutil.copytree(source/"inbox",root/"inbox",dirs_exist_ok=True)
    org.sync(root)
    for spec in advisor.read(source/"reviewed-claims.json"):
        claim=dict(spec)
        doc=claim.pop("source");needle=claim.pop("needle")
        hits=org.document(root,"owner",doc)["hits"]
        matches=[h for h in hits if needle in h["quote"]]
        if len(matches)!=1:
            raise LayerError("Synthetic claim fixture must resolve uniquely.")
        claim["citation"]=matches[0]
        org.record_claim(root,"owner",claim)
    # Fixtures simulate explicit human assertions. Not actual human review.
    advisor.activate(root,True)
    profile=advisor.load_profile(root)
    return root, profile, profile["decisions"][0]["id"]


def materialize(root, name, run):
    packet=advisor.context(root,"owner",run)["context"]
    draft=advisor.read(example_dir(name)/"reference-draft.json")
    draft["run_id"]=run
    for f in draft["findings"]:
        for field in ("refs","counter_refs"):
            resolved=[]
            for marker in f[field]:
                matches=[k for k,v in packet["evidence"].items() if "@"+v["path"]==marker]
                if len(matches)!=1:
                    raise LayerError("Fixture citation must resolve uniquely: "+marker)
                resolved.append(matches[0])
            f[field]=resolved
    return draft


def demo(path,name):
    root,profile,decision=fixture(path,name)
    run=advisor.prepare(root,"owner",decision)
    draft=materialize(root,name,run["run_id"])
    receipt=advisor.submit(root,"owner",run["run_id"],draft)
    if receipt["state"]!="structurally_accepted":
        raise LayerError("Authored synthetic draft rejected: "+str(receipt["errors"]))
    folder=Path(run["run_directory"])
    advisor.write_new(folder/"reference-draft.json",draft)
    report=folder/"sample-brief.md"
    with report.open("x",encoding="utf-8") as f:
        f.write(advisor.render(root,"owner",run["run_id"],receipt["submission_id"]))
    return {"state":"demo_complete","example":name,"decision_id":decision,
            "run_id":run["run_id"],"submission_id":receipt["submission_id"],
            "critical_gaps":run["critical_gaps"],"metrics":receipt["metrics"],
            "draft_file":str(folder/"reference-draft.json"),"brief_file":str(report),
            "notice":"Hypothetical data and pre-authored reference draft, not an LLM output, real human review or semantic assessment."}


def benchmark(path):
    root=Path(path).resolve()
    if root.exists() and (not root.is_dir() or any(root.iterdir())):
        raise LayerError("Benchmark directory must be empty.")
    root.mkdir(parents=True,exist_ok=True)
    checks=[];domains=[]
    def check(label,ok):
        checks.append({"check":label,"passed":bool(ok)})
    def blocked(fn):
        try:
            fn()
        except LayerError:
            return True
        return False
    for name in advisor.EXAMPLES:
        start=time.perf_counter()
        case=root/name
        example=demo(case,name)
        run=example["run_id"];sub=example["submission_id"]
        profile=advisor.load_profile(case);decision=profile["decisions"][0];owner=decision["owner"]
        packet=advisor.context(case,"owner",run)
        draft=materialize(case,name,run)
        critical=example["critical_gaps"]
        status=draft["recommendation"]["status"]
        prefix=name+": "
        check(prefix+"expected gaps and accepted draft",critical==EXPECTED[name] and example["metrics"]["verified_packet_citations"]>0)
        check(prefix+"resume stable context",packet==advisor.context(case,"owner",run))
        check(prefix+"configured principal enforced",blocked(lambda:advisor.context(case,"limited",run)))
        for label,modify in (
            ("unknown citation rejected",lambda x:x["findings"][0]["refs"].append("E999")),
            ("missing decision criterion rejected",lambda x:x["options"][0]["criteria"].pop()),
            ("unreviewed action rejected",lambda x:x["actions"][0].update(status="approved")),
            ("invalid run rejected",lambda x:x.update(run_id="different")),
        ):
            bad=copy.deepcopy(draft);modify(bad)
            result=advisor.submit(case,"owner",run,bad)
            check(prefix+label,result["state"]=="rejected")
        if critical:
            bad=copy.deepcopy(draft);bad["gaps"]=[]
            check(prefix+"hidden critical gaps rejected",advisor.submit(case,"owner",run,bad)["state"]=="rejected")
            bad=copy.deepcopy(draft);bad["recommendation"].update(status="proposed",conditions=[])
            check(prefix+"unqualified recommendation rejected",advisor.submit(case,"owner",run,bad)["state"]=="rejected")
            check(prefix+"conditional selection blocked",blocked(lambda:advisor.record_decision(case,"owner",run,sub,owner,"selected","O1","Synthetic only",True)))
        if name=="public-policy":
            active={x["ref"] for l in packet["context"]["lanes"] if l["claim_state"]=="conflict" for x in l["claims"] if x["state"]=="active"}
            check(prefix+"competing reviewed claims recovered",len(active)==2)
            bad=copy.deepcopy(draft)
            for f in bad["findings"]:
                f["refs"]=[r for r in f["refs"] if r not in active]
                f["counter_refs"]=[r for r in f["counter_refs"] if r not in active]
                if not f["refs"]:
                    f["kind"]="assumption"
            check(prefix+"omitted competing citations rejected",advisor.submit(case,"owner",run,bad)["state"]=="rejected")
        outcome="deferred" if critical else "selected";option=None if critical else "O1"
        check(prefix+"human confirmation required",blocked(lambda:advisor.record_decision(case,"owner",run,sub,owner,outcome,option,"Synthetic only")))
        check(prefix+"wrong owner blocked",blocked(lambda:advisor.record_decision(case,"owner",run,sub,"Wrong role",outcome,option,"Synthetic only",True)))
        record=advisor.record_decision(case,"owner",run,sub,owner,outcome,option,"Synthetic decision record for workflow testing only.",True)
        check(prefix+"decision explicitly separate",record["outcome"]==outcome and not record["identity_authenticated"] and not record["external_execution"])
        check(prefix+"duplicate decision rejected",blocked(lambda:advisor.record_decision(case,"owner",run,sub,owner,outcome,option,"Synthetic only",True)))
        review=advisor.read(advisor.template("assessment.json"))
        review.update(reviewer_role=profile["advisor"]["reviewer_role"],independent=False,notes="Synthetic self-review; not evidence of quality.")
        review["scores"]={k:{"score":2,"rationale":"Synthetic test value, not a real assessment."} for k in advisor.REVIEW_WEIGHTS}
        self_review=advisor.assess(case,"owner",run,sub,review,True)
        check(prefix+"self-review cannot meet independent rubric",not self_review["rubric_threshold_met"])
        review["independent"]=True
        independent=advisor.assess(case,"owner",run,sub,review,True)
        check(prefix+"rubric assertion distinct from verified independence",independent["rubric_threshold_met"] and not independent["independence_verified"])
        advisor.feedback(case,"owner",run,sub,"Compare source definitions explicitly before drawing conclusions.",True)
        org.sync(case)
        check(prefix+"no-change sync preserves run",advisor.context(case,"owner",run)==packet)
        next_run=advisor.prepare(case,"owner",decision["id"])["run_id"]
        continuity=advisor.context(case,"owner",next_run)["context"]["continuity"]
        check(prefix+"prior decision and reviewed lesson preserved",len(continuity["prior_decisions"])==1 and len(continuity["reviewed_lessons"])==1)
        source=next(p for p in (case/"inbox").rglob("*.md"))
        with source.open("a",encoding="utf-8") as f:
            f.write("\nSynthetic later annotation: review the scope before reuse.\n")
        org.sync(case)
        check(prefix+"changed source invalidates prior run",blocked(lambda:advisor.context(case,"owner",run)))
        latest=advisor.prepare(case,"owner",decision["id"])["run_id"]
        continuity=advisor.context(case,"owner",latest)["context"]["continuity"]
        check(prefix+"stale decision narrative omitted; method lesson retained",not continuity["prior_decisions"] and continuity["stale_decisions_requiring_review"]==1 and len(continuity["reviewed_lessons"])==1)
        domains.append({"example":name,"decision_id":decision["id"],"critical_gaps":critical,
                        "recommendation":status,"simulated_human_outcome":outcome,"metrics":example["metrics"],
                        "local_fixture_workflow_seconds":round(time.perf_counter()-start,3)})
    # Integrate with the *existing* corpus, rather than building a separate memory.
    from . import org_eval
    scale=root/"organization-scale"
    org_eval.fixture(scale,2400)
    org.sync(scale)
    advisor.initialize(scale,attach=True)
    p=advisor.read(example_dir("business")/"profile.json")
    p.update(project_id="orion_review",name="Fictional Orion portfolio",
             north_star="Compare capacity, funding and procurement for the selected initiative.",
             context="Synthetic organization fixture, 2,400 documents in six areas.",
             allowed_principals=["analyst"])
    d=p["decisions"][0];d.update(id="portfolio_review",title="Portfolio review",
             question="What evidence informs ORION-043 planning?",owner="Portfolio director")
    d["evidence_lanes"]=[{"id":a,"label":a,"areas":[a],"query":"ORION-043 "+org_eval.DATA[a][0],
                          "entity":"ORION-043","required":True,"claim":None} for a in org_eval.OPEN_AREAS]
    d["evidence_lanes"].append({"id":"people","label":"Staffing (restricted)","areas":["people"],
                              "query":"ORION-043 staffing","entity":"ORION-043","required":True,"claim":None})
    org_eval.dump(scale/"advisor/profile.json",p)
    advisor.activate(scale,True)
    start=time.perf_counter()
    prepared=advisor.prepare(scale,"analyst","portfolio_review")
    packed=advisor.context(scale,"analyst",prepared["run_id"])
    ev=packed["context"]["evidence"];snap=advisor.snapshot(scale,"analyst")
    gold={a:f"ORION-043 {org_eval.DATA[a][0]}: {44*13+(j+1)*100} {org_eval.DATA[a][1]}." for j,a in enumerate(org_eval.OPEN_AREAS)}
    recovered=sum(any(h["area"]==a and phrase in h["quote"] for h in ev.values()) for a,phrase in gold.items())
    check("scale: attach preserves existing corpus and authorized count",snap["authorized_documents"]==1999)
    check("scale: retrieve all five authorized metric passages",recovered==5)
    check("scale: restricted staffing is a required gap",prepared["critical_gaps"]==["people"] and all(h["area"]!="people" for h in ev.values()))
    check("scale: replay all evidence citations",advisor.verify_evidence(scale,"analyst",packed["context"])==len(ev))
    check("scale: non-configured principal cannot resume",blocked(lambda:advisor.context(scale,"director",prepared["run_id"])))
    scale_result={"documents":2400,"authorized_documents":snap["authorized_documents"],
                  "expected_metric_passages":5,"recovered_metric_passages":recovered,
                  "packet_citations":len(ev),"critical_gaps":prepared["critical_gaps"],
                  "local_prepare_and_checks_seconds":round(time.perf_counter()-start,3)}
    passed=sum(c["passed"] for c in checks)
    return {"state":"benchmark_complete","synthetic":True,"live_model_used":False,"independent_semantic_review_performed":False,
            "passed":passed,"failed":len(checks)-passed,"checks":checks,"domains":domains,"scale_integration":scale_result}
