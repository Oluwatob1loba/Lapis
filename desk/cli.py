"""Command line: desk init | fetch | derive | rules | export | build."""
from __future__ import annotations

import argparse
import json
import sys

from . import pipeline
from .config import connect


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=1, default=str))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="desk", description="Macro Desk local pipeline")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="create the database and register series")
    sub.add_parser("migrate", help="back up and migrate publication dates (P-1)")
    pf = sub.add_parser("fetch", help="fetch raw sources into the store")
    pf.add_argument("--only", default="", help="comma-separated series ids")
    sub.add_parser("derive", help="recompute derived series from stored data")
    pr = sub.add_parser("rules", help="evaluate the state rules")
    pr.add_argument("--history-start", default="2010-01-01")
    sub.add_parser("export", help="write the site JSON")
    sub.add_parser("doctor", help="check the local setup, database and keys")
    pb = sub.add_parser("build", help="full pipeline: init, fetch, derive, rules, export")
    pb.add_argument("--only", default="", help="comma-separated series ids")
    pb.add_argument("--history-start", default="2010-01-01")
    args = p.parse_args(argv)

    if args.cmd == "init":
        pipeline.init()
        _print({"ok": True, "db": str(pipeline.connect.__module__)})
    elif args.cmd == "migrate":
        _print(pipeline.run_migrate())
    elif args.cmd == "fetch":
        conn = pipeline.init()
        only = set(x for x in args.only.split(",") if x) or None
        res = pipeline.fetch_all(conn, only)
        res.pop("ephemeral", None)
        _print(res)
    elif args.cmd == "derive":
        conn = pipeline.init()
        _print(pipeline.run_derive(conn))
    elif args.cmd == "rules":
        conn = pipeline.init()
        _print(pipeline.run_rules(conn, args.history_start))
    elif args.cmd == "export":
        conn = connect()
        _print(pipeline.run_export(conn))
    elif args.cmd == "doctor":
        _print(pipeline.doctor())
    elif args.cmd == "build":
        only = set(x for x in args.only.split(",") if x) or None
        _print(pipeline.build(only, args.history_start))
    return 0


if __name__ == "__main__":
    sys.exit(main())
