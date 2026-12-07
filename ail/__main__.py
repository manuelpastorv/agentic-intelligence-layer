"""Command-line interface."""
import argparse
import json
import sys
from pathlib import Path
from . import core


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv and argv[0] == "org":
        from .org_cli import main as org_main
        return org_main(argv[1:])
    if argv and argv[0] == "advisor":
        from .advisor_cli import main as advisor_main
        return advisor_main(argv[1:])
    p = argparse.ArgumentParser(prog="python -m ail", description="A local, source-bound intelligence layer.")
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("init", "catalog", "record", "ingest", "status", "query", "brief", "verify", "render", "benchmark"):
        s = sub.add_parser(name)
        s.add_argument("--workspace", default="workspace", help="Local private workspace directory")
        if name == "init":
            s.add_argument("--demo", action="store_true")
        if name in {"query", "brief"}:
            s.add_argument("question")
            s.add_argument("--scope", required=name == "brief")
            s.add_argument("--as-of", help="Observation date cutoff, YYYY-MM-DD")
        if name == "brief":
            s.add_argument("--baseline")
            s.add_argument("--actual")
            s.add_argument("--output", required=True, help="Output JSON path; choose a private workspace")
        if name == "record":
            s.add_argument("fact", help="Reviewed JSON fact with the documented fields")
            s.add_argument("--reviewed", required=True, action="store_true", help="Affirm human review of the source, meaning, scope and date")
        if name in {"verify", "render"}:
            s.add_argument("artifact")
    a = p.parse_args(argv)
    try:
        if a.command == "init":
            r = {"workspace": str(core.initialize(a.workspace, a.demo)), "status": "initialized"}
        elif a.command == "catalog":
            r = core.catalog(a.workspace)
        elif a.command == "record":
            r = core.record(a.workspace, core.read_json(Path(a.fact)))
        elif a.command == "ingest":
            r = core.ingest(a.workspace)
        elif a.command == "status":
            r = core.status(a.workspace)
        elif a.command == "query":
            r = core.query(a.workspace, a.question, a.scope, a.as_of)
        elif a.command == "brief":
            r = core.brief(a.workspace, a.question, a.scope, a.baseline, a.actual, a.as_of)
            target = Path(a.output).resolve()
            root = core.workspace(a.workspace)
            if root / "deliverables" not in target.parents:
                raise core.LayerError("Brief output must be inside the workspace deliverables directory.")
            if target.exists():
                raise core.LayerError("Output already exists. Use a new file to preserve prior work.")
            core.atomic_json(target, r)
        elif a.command == "verify":
            r = core.verify(a.workspace, core.read_json(Path(a.artifact)))
        elif a.command == "render":
            print(core.markdown_brief(a.workspace, core.read_json(Path(a.artifact))), end="")
            return 0
        else:
            from .evaluation import benchmark
            r = benchmark(a.workspace)
        print(json.dumps(r, indent=2, ensure_ascii=False, allow_nan=False))
        return 1 if r.get("status") == "rejected" or r.get("failed", 0) else 0
    except (core.LayerError, OSError, ValueError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
