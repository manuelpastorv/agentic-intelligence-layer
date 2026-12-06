"""CLI for the organizational intelligence layer."""
import argparse
import json
import sys
import time
from pathlib import Path
from . import org
from .core import LayerError


def main(argv=None):
    p=argparse.ArgumentParser(prog="python -m ail org",description="Cumulative organizational corpus.")
    sub=p.add_subparsers(dest="command",required=True)
    for name in ("init","sync","watch","query","status","history","verify","catalog","document","record-claim","claims","demo","benchmark"):
        a=sub.add_parser(name)
        a.add_argument("--workspace",default="workspaces/organization")
        if name in ("query","status","history","verify","catalog","document","record-claim","claims"):
            a.add_argument("--principal",required=True,help="Configured local role; not an authenticated identity.")
        if name=="query":
            a.add_argument("question")
            a.add_argument("--area",action="append",help="Repeat for a cross-area evidence packet")
            a.add_argument("--observed-before")
            a.add_argument("--limit",type=int,default=12)
            a.add_argument("--entity")
        elif name=="record-claim":
            a.add_argument("claim")
            a.add_argument("--reviewed",required=True,action="store_true")
        elif name=="claims":
            a.add_argument("--entity",required=True)
            a.add_argument("--metric",required=True)
            a.add_argument("--scope")
            a.add_argument("--as-of")
        elif name=="catalog":
            a.add_argument("--area",action="append")
            a.add_argument("--entity")
            a.add_argument("--kind")
            a.add_argument("--observed-before")
            a.add_argument("--offset",type=int,default=0)
            a.add_argument("--limit",type=int,default=50)
        elif name=="document":
            a.add_argument("document")
            a.add_argument("--version-id",type=int)
            a.add_argument("--offset",type=int,default=0)
            a.add_argument("--limit",type=int,default=12)
        elif name=="history":
            a.add_argument("document")
        elif name=="verify":
            a.add_argument("packet")
        elif name=="demo":
            a.add_argument("--documents",type=int,default=2400,help="Multiple of six; minimum 60.")
        elif name=="benchmark":
            a.add_argument("--documents",type=int,default=2400,help="Multiple of six; minimum 1200 for scale test.")
        elif name=="watch":
            a.add_argument("--interval",type=float,default=60)
    a=p.parse_args(argv)
    try:
        if a.command=="init":
            result=org.init(a.workspace)
        elif a.command=="sync":
            result=org.sync(a.workspace)
        elif a.command=="watch":
            if not 1<=a.interval<=86400:
                raise LayerError("Interval must be 1–86400 seconds.")
            while True:
                print(json.dumps(org.sync(a.workspace),ensure_ascii=False),flush=True)
                time.sleep(a.interval)
        elif a.command=="query":
            result=org.query(a.workspace,a.question,a.principal,a.area,a.observed_before,a.limit,a.entity)
        elif a.command=="record-claim":
            result=org.record_claim(a.workspace,a.principal,json.loads(Path(a.claim).read_text(encoding="utf-8")))
        elif a.command=="claims":
            result=org.claims(a.workspace,a.principal,a.entity,a.metric,a.scope,a.as_of)
        elif a.command=="catalog":
            result=org.catalog(a.workspace,a.principal,a.area,a.entity,a.kind,a.observed_before,a.offset,a.limit)
        elif a.command=="document":
            result=org.document(a.workspace,a.principal,a.document,a.version_id,a.offset,a.limit)
        elif a.command=="status":
            result=org.status(a.workspace,a.principal)
        elif a.command=="history":
            result=org.history(a.workspace,a.principal,a.document)
        elif a.command=="verify":
            result=org.verify(a.workspace,a.principal,json.loads(Path(a.packet).read_text(encoding="utf-8")))
        elif a.command=="demo":
            from .org_eval import fixture
            result=fixture(a.workspace,a.documents)
        else:
            from .org_eval import benchmark
            result=benchmark(a.workspace,a.documents)
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 1 if result.get("state")=="rejected" or result.get("failed",0) else 0
    except KeyboardInterrupt:
        return 0
    except (LayerError,OSError,ValueError) as exc:
        print(json.dumps({"state":"blocked","reason":str(exc)},ensure_ascii=False),file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
