"""Step 1 tests: External evidence ids, per-series staleness (D-048), net liquidity window.

Pack names kept: TEST-EVID-ID, TEST-STALE-PER-SERIES, TEST-US-STALE-BASIS, TEST-US-WINDOW-SHOWN.
Normative spec: return 01 sections 1.3, 1.4, 2 and 9.
"""
from __future__ import annotations

import json
import re
import shutil
import sqlite3
import subprocess
from datetime import date, timedelta
from pathlib import Path

import pytest

from desk import benchmarks, config, rules
from desk.rules import Book

REPO = Path(__file__).resolve().parent.parent
SCHEMA = (REPO / "desk" / "schema.sql").read_text(encoding="utf-8")

FROZEN_HASHES = {
    "US.T1.GROWTH_SLACK": "f11864dc583dbf595731d41389e4770e49e987e44f10940919d11f24b094f4bc",
    "US.T2.INFLATION": "89bc49908553825aec8c3cd2ec1547c8622d71a7600fdef94d6bd48a6be12332",
    "US.T3.POLICY_LIQUIDITY": "0990aacd388a12a241e39f9be720f606d90151e87c73cca9f6fe284e0adaa739",
    "US.T4.EXTERNAL": "bf85984877ae80cc498063ac031cf00ca104b1475ff4bb74ef639c4110538f9f",
    "US.T5.MARKET_PRICING": "04db2a69734967943574c9f0b9e5dad266698873572acb8b8ba17e7fe504dc31",
    "US.R1.RATES": "0424e71f5720ec7ea86f468802b088dbbb0e00f256053dbd259b4206adfe5683",
}

STALE_FIELDS = {"series_id", "last_obs_date", "period_end", "age_days", "lag_days", "lag_basis", "lag_n",
                "release_interval_days", "grace_days", "stale_after_days", "next_release_expected",
                "stale", "stale_reason"}


def _book(series: dict[str, list[tuple[str, float]]]) -> Book:
    b = Book.__new__(Book)
    b.rows = {sid: [(d, d, float(v)) for d, v in rows] for sid, rows in series.items()}
    return b


def test_evid_id():
    """TEST-EVID-ID: both derived ids appear once in the External evidence; the US.T4.EXTERNAL
    hash is byte-identical to the frozen value; the External benchmark still has a hit rate for old
    and new records; the tile text still renders."""
    book = _book({
        "US.S5.DOLLAR_BROAD_CHG3M": [("2026-12-18", 5.47)],
        "US.S5.DOLLAR_BROAD_PCT": [("2026-12-18", 94.8)],
    })
    r = rules.t4_external(book, "2026-12-24")
    ids = [i["series_id"] for i in r["inputs"]]
    assert ids == ["US.S5.DOLLAR_BROAD_CHG3M", "US.S5.DOLLAR_BROAD_PCT"]
    assert ids.count("US.S5.DOLLAR_BROAD_CHG3M") == 1
    assert ids.count("US.S5.DOLLAR_BROAD_PCT") == 1
    assert "US.S5.DOLLAR_BROAD" not in ids
    assert r["breadth"] == "2 of 2 present"
    assert r["label"] == "Strengthening" and r["sublabel"] == "High"

    # every frozen hash byte-identical (new vector rules freeze in TEST-US-VECTOR-FREEZE)
    by_id = {r["id"]: r for r in rules.RULES + rules.OBJECT_RULES}
    for rid, sha in FROZEN_HASHES.items():
        assert rules.rule_hash(by_id[rid]) == sha, rid

    db = REPO / "data" / "desk.sqlite"
    if db.exists():
        conn = sqlite3.connect(db)
        conn.row_factory = sqlite3.Row
        for rid, sha in FROZEN_HASHES.items():
            got = conn.execute("SELECT definition_sha256 FROM state_rule WHERE rule_id=?", (rid,)).fetchone()
            assert got and got["definition_sha256"] == sha, rid
        # stored latest External record carries the two derived ids
        row = conn.execute("SELECT evidence FROM v_state_current WHERE rule_id='US.T4.EXTERNAL' "
                           "ORDER BY as_of DESC LIMIT 1").fetchone()
        if row:
            stored = json.loads(row["evidence"])
            assert [i["series_id"] for i in stored["inputs"]] == \
                ["US.S5.DOLLAR_BROAD_CHG3M", "US.S5.DOLLAR_BROAD_PCT"]
        # the benchmark reader takes the new ids and still reports a hit rate
        rep = benchmarks.compute(conn)["US.T4.EXTERNAL"]
        assert rep["hit_rate"]["n"] > 0 and rep["hit_rate"]["rate"] is not None

    # stored records are append-only: the old base id and the new derived ids both resolve
    new = {"inputs": [
        {"series_id": "US.S5.DOLLAR_BROAD_CHG3M", "feature": {"chg3m_pct": 5.47}},
        {"series_id": "US.S5.DOLLAR_BROAD_PCT", "feature": {"percentile": 94.8}},
    ]}
    old = {"inputs": [
        {"series_id": "US.S5.DOLLAR_BROAD", "feature": {"chg3m_pct": 5.47}},
        {"series_id": "US.S5.DOLLAR_BROAD", "feature": {"percentile": 94.8}},
    ]}
    assert benchmarks.reference_value("US.T4.EXTERNAL", new) == 5.47
    assert benchmarks.reference_value("US.T4.EXTERNAL", old) == 5.47
    pairs = [("Steady", 0.0), ("Steady", 0.1), ("Strengthening", 5.0), ("Strengthening", 5.2),
             ("Strengthening", 5.5), ("Strengthening", 5.6)]
    rows = [{"as_of": f"2024-{i + 1:02d}-28", "label": lab, "ref": ref} for i, (lab, ref) in enumerate(pairs)]
    rep = benchmarks.summarize("US.T4.EXTERNAL", rows)
    assert rep["hit_rate"]["n"] == 1 and rep["hit_rate"]["hits"] == 1
    assert rep["hit_rate"]["rate"] == 1.0

    # tile text still renders (site/src/lib/format.js) for both id shapes
    node = shutil.which("node")
    board_p = REPO / "site" / "public" / "data" / "board.json"
    if not node or not board_p.exists():
        pytest.skip("node or site export not available for the tile text check")
    fmt = (REPO / "site" / "src" / "lib" / "format.js").as_uri()
    js = f"""
import {{ tileRead, tileFigure }} from {json.dumps(fmt)};
import fs from "node:fs";
const board = JSON.parse(fs.readFileSync({json.dumps(str(board_p))}, "utf8"));
const ext = board.tiles.find((t) => t.id === "external");
const old = JSON.parse(JSON.stringify(ext));
old.evidence.stale = false;
old.evidence.inputs = [
  {{ series_id: "US.S5.DOLLAR_BROAD", obs_date: "2026-12-18", value: 5.47, feature: {{ chg3m_pct: 5.47 }} }},
  {{ series_id: "US.S5.DOLLAR_BROAD", obs_date: "2026-12-18", value: 94.8, feature: {{ percentile: 94.8 }} }},
];
const fresh = JSON.parse(JSON.stringify(ext));
fresh.evidence.stale = false;
fresh.evidence.inputs = [
  {{ series_id: "US.S5.DOLLAR_BROAD_CHG3M", obs_date: "2026-12-18", value: 5.47, feature: {{ chg3m_pct: 5.47 }} }},
  {{ series_id: "US.S5.DOLLAR_BROAD_PCT", obs_date: "2026-12-18", value: 94.8, feature: {{ percentile: 94.8 }} }},
];
console.log(JSON.stringify({{
  oldText: tileRead(old, {{}}), oldFig: tileFigure(old),
  newText: tileRead(fresh, {{}}), newFig: tileFigure(fresh),
}}));
"""
    out = subprocess.run([node, "--input-type=module", "-e", js], capture_output=True, text=True, check=True)
    got = json.loads(out.stdout)
    for text in (got["oldText"], got["newText"]):
        assert "Broad dollar" in text and "percentile" in text
    for fig in (got["oldFig"], got["newFig"]):
        assert "Broad dollar" in fig["figure"] and "percentile" in fig["note"]


def test_stale_per_series():
    """TEST-STALE-PER-SERIES: External on 24 Dec 2026 (last observation 18 Dec) is not stale: age 6,
    stale after 12. On 30 Dec it is still not stale (age 12). On 31 Dec it is stale (age 13)."""
    cfg = config.series_by_id()["US.S5.DOLLAR_BROAD_CHG3M"]
    assert (cfg["documented_lag_days"], cfg["release_interval_days"], cfg["grace_days"]) == (3, 7, 2)
    r24 = rules.staleness_row("US.S5.DOLLAR_BROAD_CHG3M", "2026-12-18", "2026-12-24", "D", cfg, [])
    assert r24["period_end"] == "2026-12-18"
    assert r24["age_days"] == 6 and r24["stale_after_days"] == 12
    assert r24["stale"] is False and r24["lag_basis"] == "documented"
    assert r24["next_release_expected"] == "2026-12-28"
    r30 = rules.staleness_row("US.S5.DOLLAR_BROAD_CHG3M", "2026-12-18", "2026-12-30", "D", cfg, [])
    assert r30["age_days"] == 12 and r30["stale"] is False
    r31 = rules.staleness_row("US.S5.DOLLAR_BROAD_CHG3M", "2026-12-18", "2026-12-31", "D", cfg, [])
    assert r31["age_days"] == 13 and r31["stale"] is True

    # period end: the date for daily and weekly, month end for monthly, quarter end for quarterly
    assert rules.period_end("2026-11-01", "M") == "2026-11-30"
    assert rules.period_end("2026-02-01", "M") == "2026-02-28"
    assert rules.period_end("2026-07-01", "Q") == "2026-09-30"
    assert rules.period_end("2026-01-01", "Q") == "2026-03-31"
    assert rules.period_end("2026-12-19", "W") == "2026-12-19"
    assert rules.period_end("2026-12-18", "D") == "2026-12-18"

    # the worked rows of return 01 section 2.3, as of 24 December 2026
    reg = config.series_by_id()
    cases = [
        ("US.S1.GDP_REAL", "2026-09-01", 85, 132, False),
        ("US.S1.PAYROLLS", "2026-11-01", 24, 46, False),
        ("US.S1.UNRATE", "2026-11-01", 24, 46, False),
        ("US.S2.CLAIMS", "2026-12-19", 5, 14, False),
        ("US.S3.CPI_CORE", "2026-11-01", 24, 52, False),
        ("US.S3.PCE_CORE", "2026-11-01", 24, 68, False),
        ("US.S4.EFFR", "2026-12-23", 1, 6, False),
        ("US.S4.FED_ASSETS", "2026-12-16", 8, 10, False),
        ("US.S4.ON_RRP", "2026-12-24", 0, 5, False),
        ("US.S4.TGA", "2026-12-23", 1, 6, False),
        ("US.S5.DOLLAR_BROAD", "2026-12-18", 6, 12, False),
        ("US.S6.UST_10Y", "2026-12-24", 0, 5, False),
        ("US.S6.UST_10Y_REAL", "2026-12-24", 0, 5, False),
        ("US.S6.TERM_PREM_10Y", "2026-12-24", 0, 7, False),
    ]
    for sid, obs, age, after, stale in cases:
        c = reg[sid]
        row = rules.staleness_row(sid, obs, "2026-12-24", c["freq"], c, [])
        assert row["age_days"] == age, sid
        assert row["stale_after_days"] == after, sid
        assert row["stale"] is stale, sid
        assert row["lag_basis"] == "documented" and row["lag_n"] == 0, sid

    # through evaluate(): External on 24 Dec data reads a label, not stale, with the new fields
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.executemany(
        "INSERT INTO observation (series_id, obs_date, published_at, value, origin) VALUES (?,?,?,?,?)",
        [("US.S5.DOLLAR_BROAD_CHG3M", "2026-12-18", "2026-12-18", 5.47, "derived"),
         ("US.S5.DOLLAR_BROAD_PCT", "2026-12-18", "2026-12-18", 94.8, "derived"),
         ("US.S6.UST_10Y", "2026-12-24", "2026-12-24", 4.9, "raw")])
    recs = rules.evaluate(conn, "2026-11-01")
    t4 = [r for r in recs if r["rule_id"] == "US.T4.EXTERNAL" and r["as_of"] == "2026-12-24"]
    assert t4, "External record for 24 Dec missing"
    rec = t4[0]
    assert rec["label"] == "Strengthening" and rec["sublabel"] == "High"
    ev = rec["evidence"]
    assert ev["stale"] is False
    assert [i["series_id"] for i in ev["ragged_edge"]["inputs"]] == \
        ["US.S5.DOLLAR_BROAD_CHG3M", "US.S5.DOLLAR_BROAD_PCT"]
    for row in ev["ragged_edge"]["inputs"]:
        assert STALE_FIELDS <= set(row)
        assert row["last_obs_date"] == "2026-12-18" and row["period_end"] == "2026-12-18"
        assert row["age_days"] == 6 and row["stale_after_days"] == 12
        assert row["lag_days"] == 3 and row["lag_basis"] == "documented" and row["lag_n"] == 0
        assert row["release_interval_days"] == 7 and row["grace_days"] == 2
        assert row["next_release_expected"] == "2026-12-28"
        assert row["stale"] is False and row["stale_reason"] is None

    # a derived series is stale when any parent is stale and shows the oldest parent
    book = _book({
        "US.S6.UST_10Y": [("2026-12-18", 4.9)],           # age 6, stale after 5: stale
        "US.S6.UST_10Y_REAL": [("2026-12-24", 2.1)],      # age 0: fresh
        "US.S6.BREAKEVEN_10Y": [("2026-12-24", 2.17)],
    })
    row = rules.series_staleness(book, "US.S6.BREAKEVEN_10Y", "2026-12-24", "2026-12-24", reg)
    assert row["stale"] is True
    assert row["stale_reason"] == "parent stale: US.S6.UST_10Y"
    assert row["oldest_parent"] == "US.S6.UST_10Y"
    assert row["age_days"] == 6 and row["period_end"] == "2026-12-18"
    assert row["series_id"] == "US.S6.BREAKEVEN_10Y" and row["last_obs_date"] == "2026-12-24"
    # a derived series with an ephemeral parent is aged on its own cadence
    book2 = _book({"US.S5.DOLLAR_BROAD_CHG3M": [("2026-12-18", 5.47)]})
    row2 = rules.series_staleness(book2, "US.S5.DOLLAR_BROAD_CHG3M", "2026-12-18", "2026-12-24", reg)
    assert row2["stale"] is False and row2["age_days"] == 6 and row2["stale_after_days"] == 12
    assert "oldest_parent" not in row2


def test_us_stale_basis():
    """TEST-US-STALE-BASIS: rows with basis assumed are never used to estimate a lag."""
    pe = rules.month_ends("2024-01-01", "2025-12-01")  # 24 month ends
    observed = [{"period_end": d, "basis": "observed",
                 "published_at": (date.fromisoformat(d) + timedelta(days=8)).isoformat()} for d in pe[:12]]
    calendar = [{"period_end": d, "basis": "calendar",
                 "published_at": (date.fromisoformat(d) + timedelta(days=9)).isoformat()} for d in pe[12:18]]
    assumed = [{"period_end": d, "basis": "assumed",
                "published_at": (date.fromisoformat(d) + timedelta(days=40)).isoformat()} for d in pe[18:]]
    assert len(assumed) == 6 and len(observed) == 12 and len(calendar) == 6

    # assumed rows alone: no estimate, fall back to the documented lag
    lag, n = rules.observed_lag(assumed, "M")
    assert lag is None and n == 0
    # below the minimum sample (6 for monthly): no estimate
    lag, n = rules.observed_lag(observed[:5] + assumed, "M")
    assert lag is None and n == 5
    # observed rows only: lag 8, the 40-day assumed rows ignored
    lag, n = rules.observed_lag(observed + assumed, "M")
    assert lag == 8 and n == 12
    # observed and calendar both count; 90th percentile rounded up
    lag, n = rules.observed_lag(observed[:6] + calendar + assumed, "M")
    assert lag == 9 and n == 12

    # weekly sample: last 26 qualifying releases, minimum 12
    weeks = [(date(2025, 1, 4) + timedelta(days=7 * i)).isoformat() for i in range(30)]
    wk = [{"period_end": d, "basis": "observed",
           "published_at": (date.fromisoformat(d) + timedelta(days=5)).isoformat()} for d in weeks]
    lag, n = rules.observed_lag(wk + assumed, "W")
    assert lag == 5 and n == 26
    lag, n = rules.observed_lag(wk[:11] + assumed, "W")
    assert lag is None and n == 11

    # staleness_row switches to the observed lag when enough qualifying releases exist
    cfg = config.series_by_id()["US.S3.CPI_CORE"]
    row = rules.staleness_row("US.S3.CPI_CORE", "2026-11-01", "2026-12-24", "M", cfg, observed + assumed)
    assert row["lag_basis"] == "observed" and row["lag_days"] == 8 and row["lag_n"] == 12
    assert row["stale_after_days"] == 8 + 31 + 7
    row_doc = rules.staleness_row("US.S3.CPI_CORE", "2026-11-01", "2026-12-24", "M", cfg, assumed)
    assert row_doc["lag_basis"] == "documented" and row_doc["lag_days"] == 14 and row_doc["lag_n"] == 0

    # stored publication dates are formula dates in step 1, so no release qualifies
    rows = [("2025-01-01", "2025-02-10", 1.0), ("2025-02-01", "2025-03-10", 2.0)]
    assert rules.release_history(rows, "M") == []
    rel = rules.release_history(rows, "M", basis="observed")
    assert [(r["period_end"], r["published_at"], r["basis"]) for r in rel] == \
        [("2025-01-31", "2025-02-10", "observed"), ("2025-02-28", "2025-03-10", "observed")]


def test_us_window_shown():
    """TEST-US-WINDOW-SHOWN: the window length appears beside the net liquidity sub-label."""
    nl, d, i = [], date(2022, 4, 20), 0
    while d <= date(2026, 12, 16):
        nl.append((d.isoformat(), 5000.0 + i * 10.0))
        d += timedelta(days=7)
        i += 1
    assert len(nl) == 244
    effr, d = [], date(2026, 10, 1)
    while d <= date(2026, 12, 24):
        effr.append((d.isoformat(), 4.14))
        d += timedelta(days=1)
    r = rules.t3_policy(_book({"US.S4.EFFR": effr, "US.S4.NET_LIQ": nl}), "2026-12-24")
    assert r["label"] == "On hold" and r["sublabel"] == "Ample"
    assert r["features"]["net_liquidity_window_start"] == "2022-04-20"
    assert r["features"]["net_liquidity_window_years"] == 4.7

    board_p = REPO / "site" / "public" / "data" / "board.json"
    if board_p.exists():
        board = json.loads(board_p.read_text(encoding="utf-8"))
        tile = next(t for t in board["tiles"] if t["id"] == "policy_liquidity")
        years = tile["evidence"]["features"]["net_liquidity_window_years"]
        assert tile["sublabel"] in ("Ample", "Neutral", "Tight")
        assert re.fullmatch(r"window: \d+\.\d years", tile["sublabel_window"] or "")
        assert tile["sublabel_window"] == f"window: {years} years"
    tpl = (REPO / "site" / "src" / "components" / "TileCard.svelte").read_text(encoding="utf-8")
    assert "tile.sublabel_window" in tpl
