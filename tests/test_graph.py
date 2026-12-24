"""Transmission graph tests: twelve edges, rung 0 claim cards, ladder guards, seeding, export."""
from __future__ import annotations

import copy
import sqlite3
from pathlib import Path

import pytest

from desk import graph

SCHEMA = (Path(__file__).resolve().parent.parent / "desk" / "schema.sql").read_text(encoding="utf-8")


def _conn():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def _mini():
    """A tiny valid graph: one series node, one concept node, one hypothesis edge with a rung 0 card."""
    return {
        "country": "US", "version": 1,
        "nodes": [
            {"id": "US.S4.EFFR", "kind": "series", "title": "Effective fed funds rate"},
            {"id": "US.C.TEST", "kind": "concept", "title": "Test concept"},
        ],
        "edges": [{
            "edge_id": "E99", "src": "US.S4.EFFR", "dst": "US.C.TEST", "edge_type": "hypothesis",
            "sign": "+", "lag_value": 3, "lag_unit": "months", "confidence": "unestimated",
            "mechanism": "A mechanism.", "evidence_refs": "docs/12", "claim_ref": "E99", "trial_id": "RT-E99",
        }],
        "claims": {"E99": {
            "claim_id": "E99", "edge_id": "E99", "status": "hypothesis", "rung": 0, "trial_id": "RT-E99",
            "mechanism": "A mechanism.", "prediction": "If X moves, Y moves within 3 months.",
            "against": "Y does not move.", "test_window": "2015-01 to 2026-11", "source": "docs/12",
            "_file": "config/graph/claims/E99.yaml", "_sha256": "0" * 64,
        }},
    }


def test_config_graph_is_valid_and_has_twelve_edges():
    g = graph.load_graph()
    assert graph.problems(g) == []
    assert len(g["edges"]) == 12
    kinds = [e["edge_type"] for e in g["edges"]]
    assert kinds.count("identity") == 6
    assert kinds.count("hypothesis") == 6
    assert kinds.count("causal") == 0 and kinds.count("association") == 0
    assert len(g["claims"]) == 6


def test_every_hypothesis_edge_has_a_complete_rung0_card():
    g = graph.load_graph()
    by_id = {e["edge_id"]: e for e in g["edges"]}
    for eid in ("E07", "E08", "E09", "E10", "E11", "E12"):
        e = by_id[eid]
        card = g["claims"][e["claim_ref"]]
        assert card["edge_id"] == eid and card["status"] == "hypothesis" and card["rung"] == 0
        assert card["trial_id"] == e["trial_id"]
        for f in ("mechanism", "prediction", "against", "test_window", "source", "why_not_causal"):
            assert str(card.get(f, "")).strip(), f"{eid} missing {f}"
        assert " to " in card["test_window"]
        assert card["confounders"], f"{eid} needs a written confounder list"
        assert len(card["_sha256"]) == 64
        # no estimated coefficients: the card carries a prediction, not a fitted number
        assert "estimate" not in card and "coefficient" not in card


def test_identity_edges_carry_no_claim_and_no_trial():
    g = graph.load_graph()
    for e in g["edges"]:
        if e["edge_type"] == "identity":
            assert not e.get("claim_ref") and not e.get("trial_id")
            assert e["mechanism"].lower().startswith("arithmetic")


def test_causal_edge_without_claim_card_fails():
    g = _mini()
    g["edges"][0]["edge_type"] = "causal"
    g["edges"][0]["claim_ref"] = None
    g["claims"] = {}
    probs = graph.problems(g)
    assert any("causal edge needs a claim card" in p for p in probs)


def test_causal_edge_with_a_hypothesis_card_fails():
    g = _mini()
    g["edges"][0]["edge_type"] = "causal"
    probs = graph.problems(g)
    assert any("must have status in" in p for p in probs)
    assert any("missing design" in p or "missing treatment" in p for p in probs)


def test_association_edge_needs_a_non_planned_trial():
    g = _mini()
    g["edges"][0]["edge_type"] = "association"
    g["edges"][0]["claim_ref"] = None
    g["claims"] = {}
    assert any("not planned" in p for p in graph.problems(g, trials={"RT-E99": "planned"}))
    assert graph.problems(g, trials={"RT-E99": "evaluated"}) == []


def test_hypothesis_edge_needs_card_and_seeded_trial():
    g = _mini()
    g["claims"] = {}
    assert any("claim card E99 not found" in p for p in graph.problems(g))
    assert any("trial row RT-E99 is not seeded" in p for p in graph.problems(_mini(), trials={}))


def test_unknown_endpoint_fails():
    g = _mini()
    g["edges"][0]["dst"] = "US.NOT.A.NODE"
    assert any("not a node or a registered series" in p for p in graph.problems(g))


def test_orphan_claim_card_fails():
    g = _mini()
    extra = copy.deepcopy(g["claims"]["E99"])
    extra.update({"claim_id": "E98", "edge_id": "E98"})
    g["claims"]["E98"] = extra
    assert any("claim card E98 is not referenced" in p for p in graph.problems(g))


def test_seed_writes_nodes_edges_and_planned_edge_trials():
    conn = _conn()
    out = graph.seed(conn)
    assert out == {"nodes": 18, "edges": 12, "claims": 6}
    assert conn.execute("SELECT COUNT(*) FROM causal_edge").fetchone()[0] == 12
    assert conn.execute("SELECT COUNT(*) FROM causal_node").fetchone()[0] == 18
    trials = {r["trial_id"]: r for r in conn.execute("SELECT * FROM rule_trial WHERE family='edge'")}
    assert set(trials) == {"RT-E01", "RT-E02", "RT-E03", "RT-E04", "RT-E05", "RT-E06"}
    for tid, r in trials.items():
        assert r["outcome"] == "planned" and r["target"].startswith("E")
        assert r["hypothesis"] and len(r["config_sha256"]) == 64
    assert trials["RT-E01"]["sample_start"] == "2015-01-01"
    assert trials["RT-E04"]["sample_start"] == "2022-04-01"
    # idempotent
    assert graph.seed(conn) == out
    assert conn.execute("SELECT COUNT(*) FROM rule_trial WHERE family='edge'").fetchone()[0] == 6


def test_export_graph_contract():
    conn = _conn()
    graph.seed(conn)
    out = graph.export_graph(conn)
    assert out["counts"] == {"identity": 6, "causal": 0, "association": 0, "hypothesis": 6}
    assert "No edge is causal" in out["note"]
    for e in out["edges"]:
        assert e["mechanism"] and e["evidence_refs"]
        if e["edge_type"] == "hypothesis":
            c = e["claim"]
            assert c["prediction"] and c["against"] and c["confounders"] and c["why_not_causal"]
            assert c["status"] == "hypothesis" and c["rung"] == 0
            assert e["trial"] and e["trial"]["outcome"] == "planned"
        else:
            assert e["claim"] is None and e["trial"] is None
