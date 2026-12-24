"""US transmission graph: load edges and claim cards, validate the ladder rules, seed, export.

Rules (docs/09 section 2, docs/10 section 8.3, docs/12 section 9.4):
- identity edges are arithmetic; they need a formula in `mechanism`, no trial, no claim card.
- hypothesis edges need a rung 0 claim card (mechanism, prediction, against, test window, source)
  and a trial row.
- association edges need a trial row that is not `planned`.
- causal edges need a full causal claim card (design, adjustment set, positivity check, ...).
"""
from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path

import yaml

from .config import CONFIG, load_series, utcnow

GRAPH_DIR = CONFIG / "graph"
EDGE_TYPES = ("identity", "causal", "association", "hypothesis")
RUNG0_FIELDS = ("mechanism", "prediction", "against", "test_window", "source")
CAUSAL_FIELDS = ("treatment", "outcome", "contrast", "time_zero", "eligibility", "design",
                 "adjustment_set", "identification_assumptions", "positivity_check",
                 "selection_notes", "sensitivity", "trial_id")
CAUSAL_CARD_STATUSES = ("proposed", "estimated", "validated")


def _text(v) -> str:
    return " ".join(str(v or "").split())


def _window(text: str) -> tuple[str, str]:
    """'2015-01 to 2026-11' -> ('2015-01-01', '2026-11-30')."""
    parts = [p.strip() for p in str(text or "").split(" to ")]
    if len(parts) != 2 or len(parts[0]) != 7 or len(parts[1]) != 7:
        raise ValueError(f"test_window must look like 'YYYY-MM to YYYY-MM', got {text!r}")
    return parts[0] + "-01", parts[1] + "-30"


def load_graph() -> dict:
    doc = yaml.safe_load((GRAPH_DIR / "edges.yaml").read_text(encoding="utf-8"))
    claims: dict[str, dict] = {}
    cdir = GRAPH_DIR / "claims"
    if cdir.exists():
        for p in sorted(cdir.glob("*.yaml")):
            card = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            cid = str(card.get("claim_id") or p.stem)
            card["claim_id"] = cid
            card["_file"] = p.relative_to(CONFIG.parent).as_posix()
            card["_sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
            claims[cid] = card
    return {"country": doc.get("country", "US"), "version": doc.get("version"),
            "nodes": doc.get("nodes") or [], "edges": doc.get("edges") or [], "claims": claims}


def problems(graph: dict, series_ids: set[str] | None = None,
             trials: dict[str, str] | None = None) -> list[str]:
    """Check the ladder rules. Returns a list of problems; empty means valid."""
    out: list[str] = []
    known_series = set(series_ids) if series_ids is not None else {s["id"] for s in load_series()}
    node_ids = [n.get("id") for n in graph["nodes"]]
    for nid in node_ids:
        if nid in known_series and any(n.get("id") == nid and n.get("kind") != "series" for n in graph["nodes"]):
            out.append(f"node {nid}: series ids must use kind series")
    if len(node_ids) != len(set(node_ids)):
        out.append("duplicate node ids")
    node_set = set(node_ids)
    for n in graph["nodes"]:
        if not n.get("id") or not n.get("title"):
            out.append(f"node {n.get('id')!r}: id and title are required")
        if n.get("kind") not in ("series", "derived", "concept"):
            out.append(f"node {n.get('id')}: kind must be series, derived or concept")
        if n.get("kind") == "series" and n["id"] not in known_series:
            out.append(f"node {n['id']}: not a registered series")
        if n.get("kind") in ("derived", "concept") and n["id"] in known_series:
            out.append(f"node {n['id']}: is a registered series, use kind series")

    def known(token: str) -> bool:
        return token in node_set or token in known_series

    edge_ids = [e.get("edge_id") for e in graph["edges"]]
    if len(edge_ids) != len(set(edge_ids)):
        out.append("duplicate edge ids")
    used_claims: set[str] = set()
    for e in graph["edges"]:
        eid = e.get("edge_id")
        etype = e.get("edge_type")
        if not eid:
            out.append("an edge has no edge_id")
            continue
        if etype not in EDGE_TYPES:
            out.append(f"{eid}: edge_type must be one of {EDGE_TYPES}")
            continue
        for side in ("src", "dst"):
            tokens = [t for t in str(e.get(side) or "").split("+") if t]
            if not tokens:
                out.append(f"{eid}: {side} is empty")
            for t in tokens:
                if not known(t):
                    out.append(f"{eid}: {side} {t} is not a node or a registered series")
        if not _text(e.get("mechanism")):
            out.append(f"{eid}: mechanism is required")
        if not _text(e.get("evidence_refs")):
            out.append(f"{eid}: evidence_refs is required")
        claim = graph["claims"].get(e.get("claim_ref")) if e.get("claim_ref") else None

        if etype == "identity":
            if e.get("claim_ref") or e.get("trial_id"):
                out.append(f"{eid}: identity edges need no claim card and no trial row")
        elif etype == "hypothesis":
            if not e.get("claim_ref"):
                out.append(f"{eid}: hypothesis edge needs a rung 0 claim card (claim_ref)")
            elif claim is None:
                out.append(f"{eid}: claim card {e['claim_ref']} not found")
            else:
                used_claims.add(e["claim_ref"])
                if claim.get("status") != "hypothesis" or int(claim.get("rung", -1)) != 0:
                    out.append(f"{eid}: card {e['claim_ref']} must have status hypothesis and rung 0")
                if claim.get("edge_id") != eid:
                    out.append(f"{eid}: card {e['claim_ref']} belongs to edge {claim.get('edge_id')}")
                for f in RUNG0_FIELDS:
                    if not _text(claim.get(f)):
                        out.append(f"{eid}: card {e['claim_ref']} is missing {f}")
                if claim.get("trial_id") != e.get("trial_id"):
                    out.append(f"{eid}: trial_id differs between edge and card")
                if not e.get("trial_id"):
                    out.append(f"{eid}: hypothesis edge needs a trial_id")
                elif trials is not None and e["trial_id"] not in trials:
                    out.append(f"{eid}: trial row {e['trial_id']} is not seeded")
        elif etype == "association":
            if not e.get("trial_id"):
                out.append(f"{eid}: association edge needs an evaluated trial row")
            elif trials is not None:
                if e["trial_id"] not in trials:
                    out.append(f"{eid}: trial row {e['trial_id']} is not seeded")
                elif str(trials[e["trial_id"]] or "") in ("", "planned"):
                    out.append(f"{eid}: association edge needs a trial row that is not planned")
        elif etype == "causal":
            if not e.get("claim_ref") or claim is None:
                out.append(f"{eid}: causal edge needs a claim card; without one it is an association or a hypothesis")
            else:
                used_claims.add(e["claim_ref"])
                if claim.get("status") not in CAUSAL_CARD_STATUSES:
                    out.append(f"{eid}: causal card {e['claim_ref']} must have status in {CAUSAL_CARD_STATUSES}")
                if claim.get("edge_id") != eid:
                    out.append(f"{eid}: card {e['claim_ref']} belongs to edge {claim.get('edge_id')}")
                for f in CAUSAL_FIELDS:
                    if not _text(claim.get(f)):
                        out.append(f"{eid}: causal card {e['claim_ref']} is missing {f}")
                if not any(k in claim for k in ("estimate", "estimator", "uncertainty")):
                    out.append(f"{eid}: causal card {e['claim_ref']} needs estimator, estimate or uncertainty (or 'not yet estimated')")
                if trials is not None and (not e.get("trial_id") or e["trial_id"] not in trials):
                    out.append(f"{eid}: causal edge needs a seeded trial row")
    for cid in graph["claims"]:
        if cid not in used_claims:
            out.append(f"claim card {cid} is not referenced by any edge")
    return out


def validate(graph: dict | None = None, trials: dict[str, str] | None = None) -> dict:
    g = graph or load_graph()
    probs = problems(g, trials=trials)
    if probs:
        raise ValueError("transmission graph is invalid:\n  - " + "\n  - ".join(probs))
    return g


def seed(conn: sqlite3.Connection) -> dict:
    """Write the graph into causal_node and causal_edge and seed the planned edge trial rows."""
    g = load_graph()
    now = utcnow()
    # planned trial rows first, so the hypothesis edges validate against them
    for e in g["edges"]:
        if e.get("edge_type") != "hypothesis" or not e.get("trial_id"):
            continue
        card = g["claims"].get(e.get("claim_ref")) or {}
        try:
            start, end = _window(card.get("test_window"))
        except ValueError:
            start, end = "2010-01-01", "2026-11-30"
        conn.execute(
            """INSERT OR IGNORE INTO rule_trial (trial_id, family, target, rule_id, rule_version,
                 config_sha256, hypothesis, sample_start, sample_end, vintage_policy, break_policy,
                 embargo_months, metrics_json, outcome, notes, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (e["trial_id"], "edge", e["edge_id"], None, None, card.get("_sha256"),
             _text(card.get("prediction")), start, end,
             "Vintage-first replay where available, else latest vintage", "none", 3, "{}",
             "planned", f"Rung 0 hypothesis card {e.get('claim_ref')}; trial planned (docs/12 section 9.4).",
             now),
        )
    trials = {r["trial_id"]: r["outcome"] for r in conn.execute("SELECT trial_id, outcome FROM rule_trial")}
    validate(g, trials=trials)
    for n in g["nodes"]:
        conn.execute(
            "INSERT OR REPLACE INTO causal_node (node_id, kind, title, country) VALUES (?,?,?,?)",
            (n["id"], n["kind"], n["title"], g["country"]),
        )
    for e in g["edges"]:
        conn.execute(
            """INSERT OR REPLACE INTO causal_edge (edge_id, src, dst, edge_type, sign, lag_value,
                 lag_unit, confidence, mechanism, evidence_refs, claim_ref, trial_id, promoted_at,
                 promotion_ref, demotion_note, valid_from, valid_to, created_by)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (e["edge_id"], e["src"], e["dst"], e["edge_type"], e.get("sign"), e.get("lag_value"),
             e.get("lag_unit"), e.get("confidence"), _text(e.get("mechanism")), e.get("evidence_refs"),
             e.get("claim_ref"), e.get("trial_id"), e.get("promoted_at"), e.get("promotion_ref"),
             e.get("demotion_note"), e.get("valid_from", "2010-01-01"), e.get("valid_to"),
             "config/graph/edges.yaml"),
        )
    conn.commit()
    return {"nodes": len(g["nodes"]), "edges": len(g["edges"]), "claims": len(g["claims"])}


def export_graph(conn: sqlite3.Connection) -> dict:
    g = load_graph()
    trials = {r["trial_id"]: dict(r) for r in conn.execute(
        "SELECT trial_id, outcome, sample_start, sample_end, embargo_months, notes FROM rule_trial")}
    edges_out = []
    for e in g["edges"]:
        card = g["claims"].get(e.get("claim_ref")) if e.get("claim_ref") else None
        trial = trials.get(e.get("trial_id")) if e.get("trial_id") else None
        edges_out.append({
            "edge_id": e["edge_id"], "src": e["src"], "dst": e["dst"], "edge_type": e["edge_type"],
            "sign": e.get("sign"), "lag_value": e.get("lag_value"), "lag_unit": e.get("lag_unit"),
            "confidence": e.get("confidence"), "mechanism": _text(e.get("mechanism")),
            "evidence_refs": e.get("evidence_refs"), "claim_ref": e.get("claim_ref"),
            "trial_id": e.get("trial_id"),
            "trial": trial,
            "claim": None if card is None else {
                "claim_id": card["claim_id"], "title": card.get("title"), "version": card.get("version"),
                "status": card.get("status"), "rung": card.get("rung"),
                "mechanism": _text(card.get("mechanism")), "prediction": _text(card.get("prediction")),
                "against": _text(card.get("against")), "test_window": card.get("test_window"),
                "test_window_note": _text(card.get("test_window_note")),
                "confounders": list(card.get("confounders") or []),
                "why_not_causal": _text(card.get("why_not_causal")),
                "source": _text(card.get("source")), "file": card.get("_file"), "sha256": card.get("_sha256"),
            },
        })
    counts = {t: sum(1 for e in edges_out if e["edge_type"] == t) for t in EDGE_TYPES}
    return {"generated_at": utcnow(), "country": g["country"], "nodes": g["nodes"],
            "edges": edges_out, "counts": counts,
            "note": ("No edge is causal: a causal label needs a design, and no US edge has one yet "
                     "(docs/12 section 9.4). Identity edges are arithmetic and carry no claim card.")}
