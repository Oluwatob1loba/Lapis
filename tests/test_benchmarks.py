"""Benchmark report tests: naive benchmarks for the state rules, freeze guard, redaction."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from desk import adapters, benchmarks, rules

SCHEMA = (Path(__file__).resolve().parent.parent / "desk" / "schema.sql").read_text(encoding="utf-8")


def _rows(pairs):
    return [{"as_of": f"2024-{i + 1:02d}-28", "label": lab, "ref": ref} for i, (lab, ref) in enumerate(pairs)]


def test_summarize_persistence_modal_runs():
    rows = _rows([("Range-bound", 0), ("Range-bound", 1), ("Rising", 20), ("Rising", 21), ("Falling", -20)])
    rep = benchmarks.summarize("US.T5.MARKET_PRICING", rows)
    assert rep["sample"]["months"] == 5
    assert rep["labels"]["Range-bound"] == {"count": 2, "share": 0.4}
    assert rep["modal_label"] == "Range-bound"
    assert rep["persistence_share"] == 0.5
    assert rep["flip_rate"] == 0.5
    assert rep["runs"] == {"count": 3, "median_months": 2.0, "max_months": 2}


def test_hit_rate_same_direction_flat_and_short_tail():
    # change at index 2 (Range-bound -> Rising), reference rises 3 months later: hit
    rows = _rows([("Range-bound", 0), ("Range-bound", 0), ("Rising", 20), ("Rising", 20),
                  ("Rising", 20), ("Rising", 30)])
    rep = benchmarks.summarize("US.T5.MARKET_PRICING", rows)
    assert rep["hit_rate"]["n"] == 1 and rep["hit_rate"]["hits"] == 1
    assert rep["hit_rate"]["rate"] == 1.0

    # reference unchanged 3 months later: counted as a miss (flat)
    rows2 = _rows([("Range-bound", 0), ("Rising", 20), ("Rising", 20), ("Rising", 20), ("Rising", 20)])
    rep2 = benchmarks.summarize("US.T5.MARKET_PRICING", rows2)
    assert rep2["hit_rate"]["n"] == 1 and rep2["hit_rate"]["hits"] == 0
    assert rep2["hit_rate"]["flat"] == 1
    assert rep2["hit_rate"]["rate"] == 0.0

    # a change inside the last 3 months has no outcome yet and is not counted
    rows3 = _rows([("Range-bound", 0), ("Rising", 20), ("Rising", 20), ("Rising", 20)])
    rep3 = benchmarks.summarize("US.T5.MARKET_PRICING", rows3)
    assert rep3["hit_rate"]["n"] == 0 and rep3["hit_rate"]["rate"] is None


def test_stale_and_incomplete_months_are_flagged():
    rows = _rows([("Rising", 20), ("stale", 20), ("Rising", 20)])
    rows[2]["incomplete"] = True
    rep = benchmarks.summarize("US.T2.INFLATION", rows)
    assert rep["sample"]["months"] == 2
    assert rep["sample"]["stale_months"] == 1
    assert rep["sample"]["months_missing_an_input"] == 1


def _trial_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.execute(
        """INSERT INTO rule_trial (trial_id, family, target, rule_id, rule_version, hypothesis,
             sample_start, sample_end, embargo_months, metrics_json, outcome, notes, created_at)
           VALUES ('RT-US-005','market_pricing','label','US.T5.MARKET_PRICING','1.0','h',
                   '2010-01-01','2026-11-30',3,'{}','planned','p','2026-12-23')"""
    )
    for i, (lab, ref) in enumerate([("Range-bound", 0), ("Range-bound", 1), ("Rising", 20), ("Rising", 21), ("Falling", -20)]):
        ev = {"features": {}, "inputs": [{"series_id": "US.S6.UST_10Y", "feature": {"chg63_bp": ref}}], "missing": []}
        conn.execute(
            """INSERT INTO state_record (rule_id, rule_version, entity, as_of, data_cutoff, computed_at,
                 record_kind, label, inputs_hash, evidence, rule_sha256)
               VALUES ('US.T5.MARKET_PRICING','1.0','US',?,?, 'now','rule',?, 'h', ?, 'sha')""",
            (f"2024-{i + 1:02d}-28", f"2024-{i + 1:02d}-28", lab, json.dumps(ev)),
        )
    conn.commit()
    return conn


def test_record_writes_metrics_to_trial_row():
    conn = _trial_db()
    report = benchmarks.record(conn)
    assert "US.T5.MARKET_PRICING" in report
    row = conn.execute("SELECT metrics_json, outcome, notes FROM rule_trial WHERE trial_id='RT-US-005'").fetchone()
    assert row["outcome"] == "evaluated"
    metrics = json.loads(row["metrics_json"])
    assert metrics["sample"]["months"] == 5
    assert metrics["modal_label"] == "Range-bound"
    assert "not a pass or fail" in row["notes"]


def test_frozen_rule_raises_even_after_evaluation():
    conn = _trial_db()
    conn.execute("INSERT INTO observation (series_id, obs_date, published_at, value, origin) VALUES ('US.S6.UST_10Y','2025-01-02','2025-01-02',4.5,'raw')")
    conn.execute("INSERT INTO state_rule (rule_id, version, definition_sha256) VALUES (?,?,?)",
                 (rules.RULES[0]["id"], rules.RULE_VERSION, "old-hash"))
    conn.commit()
    with pytest.raises(RuntimeError, match="frozen rule never changes in place"):
        rules.evaluate(conn, "2025-01-01")


def test_redact_removes_bea_key(monkeypatch):
    monkeypatch.setenv("BEA_API_KEY", "SECRET-KEY-123")
    s = adapters.redact("Server error for url 'https://apps.bea.gov/api/data/?UserID=SECRET-KEY-123&method=GetData'")
    assert "SECRET" not in s
    assert "UserID=***" in s
