"""Local advisory workflow CLI. Agent drafts; human asserts activation/review/decision."""
import argparse
import json
import sys
from pathlib import Path
from . import advisor
from .core import LayerError


def main(argv=None):
    p=argparse.ArgumentParser(prog="python -m ail advisor",description="Configure an evidence-grounded advisor for any project.")
    sub=p.add_subparsers(dest="command",required=True)
    names=("init","onboarding","activate","demo","prepare","context","resume","submit","render","decision","assess","feedback","status","benchmark")
    for name in names:
        a=sub.add_parser(name)
        a.add_argument("--workspace",default="workspaces/my-project")
        if name in {"prepare","context","resume","submit","render","decision","assess","feedback","status"}:
            a.add_argument("--principal",default="owner")
        if name=="init":
            a.add_argument("--attach",action="store_true",help="Attach to an existing organization workspace; preserves its sources and index.")
        elif name=="demo":
            a.add_argument("--example",choices=advisor.EXAMPLES,required=True)
        if name in {"activate","decision","assess","feedback"}:
            a.add_argument("--reviewed",required=True,action="store_true",help="Assert explicit human review; the tool does not authenticate this assertion.")
        if name=="prepare":
            a.add_argument("--decision",required=True)
            a.add_argument("--question")
            a.add_argument("--as-of")
        if name in {"context","resume","submit","render","decision","assess","feedback"}:
            a.add_argument("--run",required=True)
        if name in {"render","decision","assess","feedback"}:
            a.add_argument("--submission",required=True)
        if name=="submit":
            a.add_argument("draft",help="Agent-authored draft JSON; use context's schema.")
        elif name=="decision":
            a.add_argument("--owner",required=True)
            a.add_argument("--outcome",required=True,choices=["selected","deferred"])
            a.add_argument("--option")
            a.add_argument("--rationale",required=True)
        elif name=="assess":
            a.add_argument("review",help="Independent or self-review rubric JSON; never equate the two.")
        elif name=="feedback":
            a.add_argument("--lesson",required=True,help="General method lesson; no private facts or evidence-derived narrative.")
    a=p.parse_args(argv)
    try:
        if a.command=="init":
            r=advisor.initialize(a.workspace,a.attach)
        elif a.command=="onboarding":
            r={"questions":advisor.onboarding_questions(),"profile_template":advisor.read(advisor.template("project-profile.json"))}
        elif a.command=="activate":
            r=advisor.activate(a.workspace,a.reviewed)
        elif a.command=="demo":
            from .advisor_eval import demo
            r=demo(a.workspace,a.example)
        elif a.command=="prepare":
            r=advisor.prepare(a.workspace,a.principal,a.decision,a.question,a.as_of)
        elif a.command in ("context","resume"):
            r=advisor.context(a.workspace,a.principal,a.run)
        elif a.command=="submit":
            r=advisor.submit(a.workspace,a.principal,a.run,advisor.read(Path(a.draft)))
        elif a.command=="render":
            print(advisor.render(a.workspace,a.principal,a.run,a.submission),end="")
            return 0
        elif a.command=="decision":
            r=advisor.record_decision(a.workspace,a.principal,a.run,a.submission,a.owner,a.outcome,a.option,a.rationale,a.reviewed)
        elif a.command=="assess":
            r=advisor.assess(a.workspace,a.principal,a.run,a.submission,advisor.read(Path(a.review)),a.reviewed)
        elif a.command=="feedback":
            r=advisor.feedback(a.workspace,a.principal,a.run,a.submission,a.lesson,a.reviewed)
        elif a.command=="status":
            r=advisor.status(a.workspace,a.principal)
        else:
            from .advisor_eval import benchmark
            r=benchmark(a.workspace)
        print(json.dumps(r,indent=2,ensure_ascii=False,allow_nan=False))
        return 1 if r.get("state")=="rejected" or r.get("failed",0) else 0
    except (LayerError,OSError,ValueError,KeyError,TypeError) as exc:
        print(json.dumps({"state":"blocked","reason":str(exc)},ensure_ascii=False),file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
