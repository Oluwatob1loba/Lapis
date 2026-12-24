"""Export the public JSON the site reads. Derived state only for non-redistributable series."""
from __future__ import annotations

import json
import sqlite3
from datetime import date

from . import benchmarks, graph
from .config import SITE_DATA, load_glossary, load_series, utcnow
from .rules import PAIRS, RULES, RULE_VERSION, rule_hash


def _series_obs(conn, series_id, since="2016-01-01"):
    q = """SELECT obs_date, value, origin, value_status FROM observation o
           WHERE series_id=? AND obs_date >= ? AND published_at = (
             SELECT MAX(published_at) FROM observation o2
             WHERE o2.series_id=o.series_id AND o2.obs_date=o.obs_date)
           ORDER BY obs_date"""
    return [[r["obs_date"], r["value"]] for r in conn.execute(q, (series_id, since))]


def _latest_state(conn, rule_id):
    r = conn.execute(
        "SELECT * FROM state_record WHERE rule_id=? ORDER BY as_of DESC LIMIT 1", (rule_id,)
    ).fetchone()
    return r


def export_all(conn: sqlite3.Connection, out_dir=SITE_DATA) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    reg = load_series()
    by_id = {s["id"]: s for s in reg}
    tiles = []
    as_of = None
    for rule in RULES:
        r = _latest_state(conn, rule["id"])
        if not r:
            continue
        as_of = max(as_of or r["as_of"], r["as_of"])
        ev = json.loads(r["evidence"])
        hist = [{"as_of": x["as_of"], "label": x["label"]}
                for x in conn.execute(
                    "SELECT as_of, label FROM state_record WHERE rule_id=? AND rule_version=? ORDER BY as_of",
                    (rule["id"], r["rule_version"]))]
        tiles.append({
            "id": rule["tile"], "rule_id": rule["id"], "rule_version": r["rule_version"],
            "title": rule["title"], "label": r["label"],
            "sublabel": ev.get("sublabel"),
            "as_of": r["as_of"], "data_cutoff": r["data_cutoff"], "computed_at": r["computed_at"],
            "text": rule["text"], "evidence": ev, "history": hist,
            "rule_sha256": r["rule_sha256"],
        })
    board = {"generated_at": utcnow(), "as_of": as_of, "tiles": tiles}
    (out_dir / "board.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")

    series_out = []
    for s in reg:
        obs = _series_obs(conn, s["id"])
        latest = obs[-1] if obs else None
        series_out.append({
            "id": s["id"], "title": s["title"], "role": s.get("role"), "units": s.get("units"),
            "freq": s.get("freq"), "channel": s.get("channel"), "board_tile": s.get("board_tile"),
            "policy": s.get("policy"), "store": s.get("store"), "source": s.get("source"),
            "source_series_id": s.get("source_series_id"), "revision_class": s.get("revision_class"),
            "vintage_mode": s.get("vintage_mode"), "vintage_source": s.get("vintage_source"),
            "note": s.get("note", ""), "latest": latest, "observations": obs,
        })
    (out_dir / "series.json").write_text(json.dumps({"series": series_out}, ensure_ascii=False), encoding="utf-8")

    rules_out = [{"id": r["id"], "version": RULE_VERSION, "title": r["title"], "tile": r["tile"],
                  "text": r["text"], "inputs": r["inputs"], "sha256": rule_hash(r)} for r in RULES]
    (out_dir / "rules.json").write_text(json.dumps({"rules": rules_out, "pairs": [p[0] for p in PAIRS]},
                                                    ensure_ascii=False, indent=1), encoding="utf-8")

    bench = benchmarks.compute(conn)
    (out_dir / "benchmarks.json").write_text(
        json.dumps({"generated_at": utcnow(), "vintage_policy": benchmarks.VINTAGE_NOTE, "rules": bench},
                   ensure_ascii=False, indent=1), encoding="utf-8")

    graph_out = graph.export_graph(conn)
    (out_dir / "graph.json").write_text(json.dumps(graph_out, ensure_ascii=False, indent=1), encoding="utf-8")

    g = load_glossary()
    (out_dir / "glossary.json").write_text(json.dumps({"terms": g["terms"]}, ensure_ascii=False, default=str), encoding="utf-8")

    prov = []
    for t in tiles:
        ev = t["evidence"]
        prov.append({
            "tile": t["id"], "rule_id": t["rule_id"], "rule_version": t["rule_version"],
            "rule_sha256": t["rule_sha256"], "as_of": t["as_of"], "data_cutoff": t["data_cutoff"],
            "computed_at": t["computed_at"],
            "inputs": [{"series_id": i["series_id"], "obs_date": i["obs_date"],
                        "source": by_id.get(i["series_id"], {}).get("source"),
                        "units": by_id.get(i["series_id"], {}).get("units"),
                        "revision_class": by_id.get(i["series_id"], {}).get("revision_class"),
                        "vintage": by_id.get(i["series_id"], {}).get("vintage_source")}
                       for i in ev["inputs"]],
            "missing": ev.get("missing", []),
            "ragged_edge": ev.get("ragged_edge"),
        })
    (out_dir / "provenance.json").write_text(json.dumps({"tiles": prov}, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"tiles": len(tiles), "series": len(series_out), "as_of": as_of, "benchmarks": len(bench),
            "edges": len(graph_out["edges"])}


def _sublabel(tile, ev):
    f = ev.get("features", {})
    if tile == "policy_liquidity":
        # liquidity sub-label recomputed from evidence is not stored in features; keep simple
        return f.get("liquidity")
    if tile == "external":
        return f.get("position")
    if tile == "market_pricing":
        return f.get("driver")
    return None
