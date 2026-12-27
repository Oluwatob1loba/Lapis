"""Stage 1 tests: rules, curve classifier, store, glossary, freeze check."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from desk import config, derive, rules, store
from desk.rules import Book

SCHEMA = (Path(__file__).resolve().parent.parent / "desk" / "schema.sql").read_text(encoding="utf-8")


def make_book(series: dict[str, list[tuple[str, float]]]) -> Book:
    b = Book.__new__(Book)
    b.rows = {}
    for sid, rows in series.items():
        b.rows[sid] = [(d, d, float(v)) for d, v in rows]
    return b


def months(start_year: int, n: int) -> list[str]:
    out = []
    y, m = start_year, 1
    for _ in range(n):
        out.append(f"{y}-{m:02d}-01")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def test_pct_rank():
    assert derive.pct_rank([1, 2, 3, 4], 3) == 75.0
    assert derive.pct_rank([1, 2, 3, 4], 5) == 100.0
    assert derive.pct_rank([], 1) != derive.pct_rank([], 1)  # nan


def test_month_ends():
    me = rules.month_ends("2024-01-01", "2024-03-01")
    assert me == ["2024-01-31", "2024-02-29", "2024-03-31"]


def test_growth_expanding():
    ds = months(2024, 16)
    book = make_book({
        "US.S1.GDP_REAL": [("2025-04-01", 3.0), ("2025-07-01", 2.6)],
        "US.S1.PAYROLLS": list(zip(ds[10:14], [100000, 100150, 100300, 100450])),
        "US.S1.UNRATE": list(zip(ds, [4.1] * 15 + [4.0])),
        "US.S2.CLAIMS": [("2025-09-06", 25.0)],
    })
    r = rules.t1_growth(book, "2025-10-01")
    assert r["label"] == "Expanding"
    assert r["features"]["score_sum"] == 4
    assert r["missing"] == []


def test_growth_contracting_and_sahm_veto():
    ds = months(2024, 16)
    weak = make_book({
        "US.S1.GDP_REAL": [("2025-04-01", 0.4), ("2025-07-01", 0.6)],
        "US.S1.PAYROLLS": list(zip(ds[10:14], [100000, 100020, 100040, 100060])),
        "US.S1.UNRATE": list(zip(ds, [4.0] * 15 + [4.4])),
        "US.S2.CLAIMS": [("2025-09-06", 88.0)],
    })
    r = rules.t1_growth(weak, "2025-10-01")
    assert r["label"] == "Contracting"
    assert r["features"]["score_sum"] == -4

    # strong gauges but unemployment rises enough to trip the Sahm rule
    un = [4.0] * 4 + [4.0 + 0.25 * i for i in range(1, 13)]
    sahm = make_book({
        "US.S1.GDP_REAL": [("2025-04-01", 3.0), ("2025-07-01", 3.0)],
        "US.S1.PAYROLLS": list(zip(ds[10:14], [100000, 100200, 100400, 100600])),
        "US.S1.UNRATE": list(zip(ds, un)),
        "US.S2.CLAIMS": [("2025-09-06", 20.0)],
    })
    r2 = rules.t1_growth(sahm, "2025-10-01")
    assert r2["features"]["sahm"] >= 0.5
    assert r2["veto"] is True
    assert r2["label"] == "Contracting"


def test_inflation_sticky_rising_easing():
    ds = months(2024, 16)
    hot_idx = [100 * (1.0025 ** i) for i in range(16)]
    cool_idx = [100 * (0.999 ** i) for i in range(16)]
    days = [f"2025-{m:02d}-{d:02d}" for m in range(1, 13) for d in range(1, 29)]
    days = sorted(set(days))

    def be(level_fn):
        return [(d, level_fn(i)) for i, d in enumerate(days)]

    # breakeven up 0.28 pp over the last 63 days and at its high
    be_hot = be(lambda i: 2.30 if i < len(days) - 20 else 2.58)
    book = make_book({"US.S3.CPI_CORE": list(zip(ds, hot_idx)), "US.S6.BREAKEVEN_10Y": be_hot})
    r = rules.t2_inflation(book, "2025-12-31")
    assert r["label"] == "Rising"
    assert "US.S3.PCE_CORE" in r["missing"]

    # cores cool and breakeven at the bottom of its range
    be_cool = be(lambda i: 2.60 - 0.005 * i)
    book2 = make_book({"US.S3.CPI_CORE": list(zip(ds, cool_idx)), "US.S6.BREAKEVEN_10Y": be_cool})
    r2 = rules.t2_inflation(book2, "2025-12-31")
    assert r2["label"] == "Easing"

    # one hot core, breakeven in the middle of its range
    import math
    be_mid = be(lambda i: 2.30 + 0.10 * math.sin((i - (len(days) - 1)) / 10.0))
    book3 = make_book({"US.S3.CPI_CORE": list(zip(ds, hot_idx)), "US.S6.BREAKEVEN_10Y": be_mid})
    r3 = rules.t2_inflation(book3, "2025-12-31")
    assert r3["label"] == "Sticky"


def test_policy_and_external():
    days = [f"2025-{m:02d}-{d:02d}" for m in (6, 7, 8, 9, 10) for d in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14)]
    effr = [(d, 4.00) for d in days[:63]] + [(d, 4.30) for d in days[63:]]
    nl = [(f"2025-{i:03d}", 5000 + i * 5) for i in range(1, 100)]
    book = make_book({"US.S4.EFFR": effr, "US.S4.NET_LIQ": nl})
    r = rules.t3_policy(book, "2025-12-31")
    assert r["label"] == "Tightening"
    assert r["sublabel"] in ("Ample", "Neutral", "Tight")

    ext = make_book({
        "US.S5.DOLLAR_BROAD_CHG3M": [("2025-12-01", 2.0)],
        "US.S5.DOLLAR_BROAD_PCT": [("2025-12-01", 85.0)],
    })
    r2 = rules.t4_external(ext, "2025-12-31")
    assert r2["label"] == "Strengthening"
    assert r2["sublabel"] == "High"


def test_curve_regimes():
    days = [f"2025-{m:02d}-{d:02d}" for m in range(1, 13) for d in range(1, 29)]
    days = sorted(set(days))
    base = {"US.S6.UST_3M": 4.0, "US.S6.UST_2Y": 4.1, "US.S6.UST_5Y": 4.2, "US.S6.UST_10Y": 4.3, "US.S6.UST_30Y": 4.4}
    # over the last 63 days: short +0, long +25 bp => bear steepener on 3m10s
    series = {}
    for sid, v in base.items():
        rows = [(d, v) for d in days[:-63]]
        bump = 0.25 if sid in ("US.S6.UST_10Y", "US.S6.UST_30Y") else 0.0
        rows += [(d, v + bump) for d in days[-63:]]
        series[sid] = rows
    regs = {r["pair"]: r for r in rules.curve_regimes(make_book(series), days[-1])}
    assert regs["3m10s"]["label"] == "3m10s bear steepener"
    assert regs["3m10s"]["spread_chg_bp"] == 25.0
    assert regs["2s5s"]["label"] == "2s5s little changed"
    assert regs["3m10s"]["short"] == "3m" and regs["3m10s"]["long"] == "10y"


def test_store_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "RAW", tmp_path)
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    snap = store.save_snapshot(conn, "test", "ep", "https://example.org/x?y=1", b"a,b\n1,2\n",
                               "text/csv", 200, "run_1")
    assert snap.startswith("s_")
    assert len(list(tmp_path.glob("*.gz"))) == 1
    rows = [("2025-01-01", "2025-01-02", 1.5, "ok", None), ("2025-01-02", "2025-01-03", None, "ok", None)]
    n = store.put_observations(conn, "X.Y", rows, "raw", snap, "run_1")
    assert n == 1
    got = store.load_observations(conn, "X.Y")
    assert got == [("2025-01-01", "2025-01-02", 1.5, "ok", "raw")]


def test_rule_freeze_requires_trial_row():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.execute("INSERT INTO observation (series_id, obs_date, published_at, value, origin) VALUES ('US.S6.UST_10Y','2025-01-02','2025-01-02',4.5,'raw')")
    conn.execute("INSERT INTO state_rule (rule_id, version, definition_sha256) VALUES (?,?,?)",
                 (rules.RULES[0]["id"], rules.RULE_VERSION, "old-hash"))
    with pytest.raises(RuntimeError, match="trial row"):
        rules.evaluate(conn, "2025-01-01")


def test_registry_and_glossary():
    core = config.core_series()
    assert len(core) == 19
    assert all(s.get("adapter") and s.get("policy") for s in core)
    g = config.load_glossary()
    ids = [t["id"] for t in g["terms"]]
    assert len(ids) >= 39
    assert len(ids) == len(set(ids))
    for t in g["terms"]:
        assert t.get("label") and t.get("plain") and t.get("layer")


def test_evaluate_marks_stale_when_all_inputs_are_old():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    # dollar features stop in January; yields keep going to December
    rows = []
    days = [f"2025-{m:02d}-{d:02d}" for m in range(1, 13) for d in range(1, 29)]
    days = sorted(set(days))
    for d in days[:20]:
        rows.append(("US.S5.DOLLAR_BROAD_CHG3M", d, d, 2.0, "raw"))
        rows.append(("US.S5.DOLLAR_BROAD_PCT", d, d, 85.0, "raw"))
    for i, d in enumerate(days):
        rows.append(("US.S6.UST_10Y", d, d, 4.0 + 0.01 * i, "raw"))
    conn.executemany(
        "INSERT INTO observation (series_id, obs_date, published_at, value, origin) VALUES (?,?,?,?,?)", rows)
    recs = rules.evaluate(conn, "2025-01-01")
    latest_t4 = [r for r in recs if r["rule_id"] == "US.T4.EXTERNAL" and r["as_of"] == days[-1]]
    assert latest_t4 and latest_t4[0]["label"] == "stale"
    assert latest_t4[0]["evidence"]["stale"] is True
    # the yield rule is fresh on the same date
    latest_t5 = [r for r in recs if r["rule_id"] == "US.T5.MARKET_PRICING" and r["as_of"] == days[-1]]
    assert latest_t5 and latest_t5[0]["label"] != "stale"


def test_ephemeral_series_writes_nothing(tmp_path, monkeypatch):
    from desk import adapters, pipeline

    monkeypatch.setattr(config, "DATA", tmp_path)
    monkeypatch.setattr(config, "RAW", tmp_path / "raw")
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "t.sqlite")
    monkeypatch.setattr(store, "RAW", tmp_path / "raw")
    monkeypatch.setattr(pipeline, "fetch_series", lambda: [{
        "id": "US.S5.DOLLAR_BROAD", "title": "Broad dollar", "adapter": "fred_csv",
        "policy": "ephemeral", "store": "none", "source_series_id": "DTWEXBGS",
        "freq": "D", "units": "index", "source": "FRED convenience",
    }])
    monkeypatch.setattr(adapters, "fetch_auctions", lambda terms, start="2016-01-01": {"chunks": [], "rows": []})
    monkeypatch.setattr(adapters, "fetch_fred_csv", lambda sid: [("2026-01-02", 120.0), ("2026-01-05", 121.0)])
    conn = pipeline.init()
    res = pipeline.fetch_all(conn)
    assert res["ephemeral"]["US.S5.DOLLAR_BROAD"] == [("2026-01-02", 120.0), ("2026-01-05", 121.0)]
    assert conn.execute("SELECT COUNT(*) FROM snapshot").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM observation").fetchone()[0] == 0
    assert list((tmp_path / "raw").glob("*")) == []


def test_snapshot_redacts_query_and_api_key(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "RAW", tmp_path)
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    url = "https://apps.bea.gov/api/data/?UserID=SECRET-KEY-123&method=GetData&TableName=T10101"
    snap = store.save_snapshot(conn, "US.S1.GDP_REAL", "bea_gdp", url, b"{}", "application/json", 200, "run_1")
    row = conn.execute("SELECT url_redacted, request_fingerprint FROM snapshot WHERE snapshot_id=?", (snap,)).fetchone()
    assert "SECRET" not in row["url_redacted"]
    assert row["url_redacted"] == "https://apps.bea.gov/api/data/"
    assert "SECRET" not in row["request_fingerprint"]


def test_export_contract():
    import json

    base = Path(__file__).resolve().parent.parent / "site" / "public" / "data"
    board_p = base / "board.json"
    if not board_p.exists():
        pytest.skip("site export not built yet")
    board = json.loads(board_p.read_text(encoding="utf-8"))
    rules_doc = json.loads((base / "rules.json").read_text(encoding="utf-8"))
    rules_by_id = {r["id"]: r for r in rules_doc["rules"]}
    assert len(board["tiles"]) == 5
    for t in board["tiles"]:
        assert t["rule_id"] in rules_by_id
        assert t["rule_sha256"] == rules_by_id[t["rule_id"]]["sha256"]
        assert t["data_cutoff"] <= t["as_of"]
        assert t["evidence"]["inputs"], f"{t['id']} has no inputs"
        assert t["label"] not in ("insufficient", "")
        assert len(t["history"]) > 0
    for name in ("series.json", "glossary.json", "provenance.json", "releases.json", "benchmarks.json", "graph.json"):
        assert (base / name).exists()
    graph_doc = json.loads((base / "graph.json").read_text(encoding="utf-8"))
    assert len(graph_doc["edges"]) == 12
    assert graph_doc["counts"]["identity"] == 6 and graph_doc["counts"]["hypothesis"] == 6
    bench = json.loads((base / "benchmarks.json").read_text(encoding="utf-8"))
    assert len(bench["rules"]) == 5
    for rid, rep in bench["rules"].items():
        assert rep["sample"]["months"] > 0, rid
        assert rep["modal_label"] in rep["labels"], rid
        assert 0.0 <= rep["modal_share"] <= 1.0
        assert 0.0 <= rep["persistence_share"] <= 1.0
        assert rep["chance_runs"] == 1000 and rep["chance_seed"] == 20261227
        assert rep["chance_rate"] is None or 0.0 <= rep["chance_rate"] <= 1.0
        assert rep["n_flips"] == rep["hit_rate"]["n"] and rep["n_flat"] == rep["hit_rate"]["flat"]
        assert rep["hit_rate"]["rate"] is None or 0.0 <= rep["hit_rate"]["rate"] <= 1.0


def test_no_state_record_with_future_cutoff():
    db = Path(__file__).resolve().parent.parent / "data" / "desk.sqlite"
    if not db.exists():
        pytest.skip("local database not built yet")
    conn = sqlite3.connect(db)
    bad = conn.execute("SELECT COUNT(*) FROM state_record WHERE data_cutoff > as_of").fetchone()[0]
    assert bad == 0
    versions = conn.execute("SELECT DISTINCT rule_version FROM state_record").fetchall()
    assert [v[0] for v in versions] == ["1.0"]


def test_prune_snapshots_keeps_newest(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "RAW", tmp_path)
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    s1 = store.save_snapshot(conn, "US.S6.TERM_PREM_10Y", "nyfed_acm", "https://example.org/acm.xls", b"old-bytes", "application/vnd.ms-excel", 200, "r1")
    s2 = store.save_snapshot(conn, "US.S6.TERM_PREM_10Y", "nyfed_acm", "https://example.org/acm.xls", b"new-bytes", "application/vnd.ms-excel", 200, "r2")
    assert len(list(tmp_path.glob("*.gz"))) == 2
    removed = store.prune_snapshots(conn, "nyfed_acm", 1)
    assert removed == 1
    left = [r["snapshot_id"] for r in conn.execute("SELECT snapshot_id FROM snapshot")]
    assert left == [s2]
    assert len(list(tmp_path.glob("*.gz"))) == 1
    # a snapshot still referenced by an observation is never removed
    s3 = store.save_snapshot(conn, "US.S6.TERM_PREM_10Y", "nyfed_acm", "https://example.org/acm.xls", b"third-bytes", "application/vnd.ms-excel", 200, "r3")
    store.put_observations(conn, "US.S6.TERM_PREM_10Y", [("2026-01-02", "2026-01-02", 0.6, "ok", None)], "raw", s2, "r2")
    assert store.prune_snapshots(conn, "nyfed_acm", 1) == 0
    assert conn.execute("SELECT COUNT(*) FROM snapshot").fetchone()[0] == 2
