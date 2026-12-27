"""Rate complex tests: derived legs, the object rule, export contract (docs/13)."""
from __future__ import annotations

import json
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from desk import derive, rules
from desk.rules import Book

SCHEMA = (Path(__file__).resolve().parent.parent / "desk" / "schema.sql").read_text(encoding="utf-8")


def _days(n: int) -> list[str]:
    d = date(2025, 1, 1)
    out = []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def _lin(n: int, a: float, b: float) -> list[float]:
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def make_book(series: dict[str, list[tuple[str, float]]]) -> Book:
    b = Book.__new__(Book)
    b.rows = {sid: [(d, d, float(v)) for d, v in rows] for sid, rows in series.items()}
    return b


def test_forward_formula():
    f = derive._forward(4.0, 5.0, 1.0, 2.0)
    assert abs(f - ((1.05 ** 2 / 1.04 - 1.0) * 100.0)) < 1e-9
    assert abs(f - 6.0096) < 0.001
    # 5y5y of a flat 5 percent curve is 5 percent
    assert abs(derive._forward(5.0, 5.0, 5.0, 10.0) - 5.0) < 1e-9


def test_breakeven_pair_and_spreads():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    rows = [("US.S6.UST_5Y", "2025-01-02", 4.50), ("US.S6.UST_5Y_REAL", "2025-01-02", 2.00),
            ("US.S6.UST_2Y", "2025-01-02", 4.20), ("US.S6.UST_10Y", "2025-01-02", 4.50),
            ("US.S6.UST_3M", "2025-01-02", 4.00), ("US.S6.UST_30Y", "2025-01-02", 4.90)]
    conn.executemany(
        "INSERT INTO observation (series_id, obs_date, published_at, value, origin) VALUES (?,?,?,?, 'raw')",
        [(sid, d, d, v) for sid, d, v in rows])
    n = derive.compute_breakeven_pair(conn, "US.S6.UST_5Y", "US.S6.UST_5Y_REAL", "US.S6.BREAKEVEN_5Y", "r1")
    assert n == 1
    assert derive.latest_series(conn, "US.S6.BREAKEVEN_5Y") == [("2025-01-02", 2.5)]
    derive.compute_spreads(conn, "r2")
    assert derive.latest_series(conn, "US.S6.SPREAD_2S10S") == [("2025-01-02", 0.3)]
    assert derive.latest_series(conn, "US.S6.SPREAD_3M10Y") == [("2025-01-02", 0.5)]
    assert derive.latest_series(conn, "US.S6.SPREAD_5S30S") == [("2025-01-02", 0.4)]
    # curvature = 2*5y - 2y - 10y = 9.0 - 4.2 - 4.5 = 0.3
    assert derive.latest_series(conn, "US.S6.CURV_2S5S10S") == [("2025-01-02", 0.3)]


def _full_book(n: int = 300) -> tuple[Book, list[str]]:
    days = _days(n)
    y10 = _lin(n, 4.0, 5.0)
    real = _lin(n, 1.8, 2.8)
    be = [a - b for a, b in zip(y10, real)]
    series = {
        "US.S6.UST_10Y": list(zip(days, y10)),
        "US.S6.UST_10Y_REAL": list(zip(days, real)),
        "US.S6.BREAKEVEN_10Y": list(zip(days, be)),
        "US.S6.TERM_PREM_10Y": list(zip(days, _lin(n, 0.20, 0.65))),
        "US.S6.RN_10Y": list(zip(days, [a - b for a, b in zip(y10, _lin(n, 0.20, 0.65))])),
        "US.S6.SPREAD_2S10S": list(zip(days, _lin(n, 0.00, 0.17))),
        "US.S6.SPREAD_3M10Y": list(zip(days, [0.57] * n)),
        "US.S6.SPREAD_5S30S": list(zip(days, [0.55] * n)),
        "US.S6.CURV_2S5S10S": list(zip(days, [-0.15] * n)),
        "US.S6.UST_2Y": list(zip(days, _lin(n, 4.50, 4.86))),
        "US.S6.UST_3M": list(zip(days, [4.46] * n)),
        "US.S6.UST_5Y": list(zip(days, _lin(n, 4.50, 4.87))),
        "US.S6.UST_30Y": list(zip(days, _lin(n, 5.20, 5.42))),
        "US.S4.EFFR": list(zip(days, [4.14] * n)),
        "US.S6.FWD_1Y1Y": list(zip(days, [4.97] * n)),
        "US.S6.FWD_2Y1Y": list(zip(days, [4.86] * n)),
        "US.S6.FWD_5Y5Y": list(zip(days, [5.19] * n)),
        "US.S6.BE_5Y5Y": list(zip(days, [2.16] * n)),
    }
    return make_book(series), days


def test_rate_complex_rule_vector_and_headline():
    book, days = _full_book()
    r = rules.r1_rates(book, days[-1])
    assert r["label"] == "High"  # 10y at the top of its own rising history
    assert r["sublabel"] == "real-led"
    d = r["features"]["dimensions"]
    assert d["level"]["label"] == "High" and d["level"]["percentile"] >= 80
    assert d["real"]["label"] == "High"
    assert d["curve"]["label"] == "Flat"
    assert d["priced_path"]["label"] == "Hikes"
    assert d["momentum"]["label"] == "Rising"
    assert d["curve_momentum"]["label"] == "Stable"
    assert r["features"]["identities"]["nominal_minus_real_minus_breakeven_pp"] == 0.0
    assert abs(r["features"]["identities"]["nominal_minus_rn_minus_tp_pp"]) < 1e-6
    assert r["missing"] == []
    flags = {f["id"]: f for f in r["features"]["flags"]}
    assert flags["F1"]["active"] is False  # 10y +7 bp in 21 days
    assert flags["F4"]["active"] is False  # real yield +21 bp in 63 days, below 25
    assert len(flags) == 6


def test_rate_complex_rule_insufficient_without_real():
    book, days = _full_book()
    del book.rows["US.S6.UST_10Y_REAL"]
    r = rules.r1_rates(book, days[-1])
    assert r["label"] == "insufficient"
    assert "US.S6.UST_10Y_REAL" in r["missing"]


def test_export_rates_contract():
    base = Path(__file__).resolve().parent.parent / "site" / "public" / "data"
    p = base / "rates.json"
    if not p.exists():
        import pytest
        pytest.skip("site export not built yet")
    doc = json.loads(p.read_text(encoding="utf-8"))
    assert doc["rule"]["id"] == "US.R1.RATES"
    assert doc["read"]["label"] in ("Low", "Mid", "High")
    ev = doc["read"]["evidence"]
    assert "dimensions" in ev["features"] and "flags" in ev["features"]
    assert len(doc["legs"]) >= 36
    assert {l["status"] for l in doc["legs"]} <= {"present", "derived", "missing"}
    assert len(doc["missing_legs"]) == 1  # step 4 closed foreign holdings and Fed holdings gaps
    assert doc["benchmark"]["trial_id"] == "RT-US-007"
    assert doc["benchmark"]["sample"]["months"] > 0
    assert doc["auctions"] and "bid_to_cover" in doc["auctions"][0]
