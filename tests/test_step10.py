"""Step 10 contract: data and rules for US growth (V1), external (V4) and balance sheet (V5).

The page layouts for policy, growth, balance sheet, external and equity backdrop are held
until the UI/UX spec is applied, so the checkpoint is data and rules only: frozen hashes,
identities recomputed from stored legs, benchmark records, and the not-built state of the
held object configs. US.V3.POLICY is dropped as written and has no rule.
"""
from __future__ import annotations

import json
import sqlite3
import tomllib
from pathlib import Path

from desk import rules
from desk.rules import Book, v1_growth, v4_external, v5_balance_sheet

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA = REPO / "site" / "public" / "data"
DB = REPO / "data" / "desk.sqlite"
OBJDIR = REPO / "config" / "objects"

FROZEN = {
    "US.T1.GROWTH_SLACK": "f11864dc583dbf595731d41389e4770e49e987e44f10940919d11f24b094f4bc",
    "US.T2.INFLATION": "89bc49908553825aec8c3cd2ec1547c8622d71a7600fdef94d6bd48a6be12332",
    "US.T3.POLICY_LIQUIDITY": "0990aacd388a12a241e39f9be720f606d90151e87c73cca9f6fe284e0adaa739",
    "US.T4.EXTERNAL": "bf85984877ae80cc498063ac031cf00ca104b1475ff4bb74ef639c4110538f9f",
    "US.T5.MARKET_PRICING": "04db2a69734967943574c9f0b9e5dad266698873572acb8b8ba17e7fe504dc31",
    "US.R1.RATES": "0424e71f5720ec7ea86f468802b088dbbb0e00f256053dbd259b4206adfe5683",
    "US.V2.INFLATION": "84aafb35f3b4361ee61a3b8fae50804228325adcbed3949784adfe6655085aaf",
}
NEW_FROZEN = {
    "US.V1.GROWTH": "252f3df963d29ab8f9ed6c37377551203b670a7fbbdf75f8fabf27c00276211d",
    "US.V5.BALANCE_SHEET": "e01eda0adbb01ef34d855bb8fc2badbd759f1daa7eff012120ebfeb664e35d41",
    "US.V4.EXTERNAL": "4832e6ce96652a366e8dce12f6e6af25e6f6c7dc6b17ec5847b34e7a20f487d4",
}
TRIAL_FOR = {
    "US.V1.GROWTH": "RT-US-008",
    "US.V4.EXTERNAL": "RT-US-011",
    "US.V5.BALANCE_SHEET": "RT-US-012",
}
INPUT_COUNT = {"US.V1.GROWTH": 14, "US.V4.EXTERNAL": 10, "US.V5.BALANCE_SHEET": 10}


def _db():
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _rules_by_id():
    return {r["id"]: r for r in rules.RULES + rules.OBJECT_RULES}


def _latest(conn, rule_id):
    row = conn.execute(
        "SELECT * FROM v_state_current WHERE rule_id=? ORDER BY as_of DESC LIMIT 1", (rule_id,)
    ).fetchone()
    assert row is not None, rule_id
    ev = json.loads(row["evidence"])
    return row, ev


def _latest_value(conn, sid):
    r = conn.execute(
        "SELECT obs_date, value FROM observation WHERE series_id=? ORDER BY obs_date DESC LIMIT 1", (sid,)
    ).fetchone()
    assert r is not None, sid
    return r["value"]


def _copy_book(conn) -> Book:
    b = Book(conn)
    b.rows = {k: list(v) for k, v in b.rows.items()}
    return b


def _set_last(book: Book, sid: str, value: float) -> None:
    """Replace the latest observation value of one series, keeping dates and publication dates."""
    rows = book.rows[sid]
    d, p, _v = rows[-1][:3]
    rest = rows[-1][3:]
    rows[-1] = (d, p, float(value)) + rest


# ---------------------------------------------------------------- TEST-US-VECTOR-FREEZE


def test_vector_freeze_step10():
    by_id = _rules_by_id()
    for rid, sha in {**FROZEN, **NEW_FROZEN}.items():
        assert rules.rule_hash(by_id[rid]) == sha, rid
    assert "US.V3.POLICY" not in by_id
    for rid, n in INPUT_COUNT.items():
        assert len(by_id[rid]["inputs"]) == n, rid

    conn = _db()
    for rid, sha in NEW_FROZEN.items():
        base = TRIAL_FOR[rid]
        trials = conn.execute(
            "SELECT * FROM rule_trial WHERE rule_id=? ORDER BY trial_id", (rid,)
        ).fetchall()
        assert [t["trial_id"] for t in trials] == [base, base + "-P1-1"]
        for t in trials:
            assert t["config_sha256"] == sha, t["trial_id"]
            assert t["outcome"] == "evaluated", t["trial_id"]
            assert json.loads(t["metrics_json"])["rule_id"] == rid
        assert trials[1]["input_fingerprint"], trials[1]["trial_id"]
        assert trials[0]["created_at"] <= trials[1]["created_at"]
        first = conn.execute(
            "SELECT MIN(computed_at) FROM state_record WHERE rule_id=?", (rid,)
        ).fetchone()[0]
        assert trials[0]["created_at"] <= first, rid
        # planned before the first evaluation: the base row predates the P-1 row
        assert trials[0]["created_at"] < trials[1]["created_at"]

        sr = conn.execute(
            "SELECT definition_sha256 FROM state_rule WHERE rule_id=? ORDER BY version DESC LIMIT 1",
            (rid,),
        ).fetchone()
        assert sr["definition_sha256"] == sha
        rec = conn.execute(
            "SELECT DISTINCT rule_sha256 FROM state_record WHERE rule_id=?", (rid,)
        ).fetchall()
        assert [r["rule_sha256"] for r in rec] == [sha]

    exported = {r["id"]: r["sha256"] for r in json.loads((DATA / "rules.json").read_text())["rules"]}
    for rid, sha in NEW_FROZEN.items():
        assert exported[rid] == sha, rid


# ---------------------------------------------------------------- TEST-US-IDENTITIES


def test_identities():
    conn = _db()
    # GDP growth = consumption + investment + government + net exports (percentage points)
    comp = [_latest_value(conn, s) for s in ("US.S1.GDP_CONSUMPTION", "US.S1.GDP_INVESTMENT",
                                             "US.S1.GDP_GOVERNMENT", "US.S1.GDP_NET_EXPORTS")]
    gdp = _latest_value(conn, "US.S1.GDP_REAL")
    residual = round(gdp - sum(comp), 3)
    assert abs(residual) <= 0.1
    _, ev = _latest(conn, "US.V1.GROWTH")
    assert abs(ev["features"]["identities"]["gdp_contribution_residual_pp"] - residual) < 1e-9
    assert ev["features"]["composition"]["fault"] is False

    # Assets = liabilities + capital within USD 1 million; net liquidity identity
    assets = _latest_value(conn, "US.S4.FED_ASSETS_H41")
    liabc = _latest_value(conn, "US.S6.H41_TOTAL_LIABC")
    assert abs(assets - liabc) <= 1.0
    _, ev5 = _latest(conn, "US.V5.BALANCE_SHEET")
    assert abs(ev5["features"]["identities"]["assets_minus_liabilities_capital_usd_m"]) <= 1.0
    nl = _latest_value(conn, "US.S4.NET_LIQ")
    on_rrp = _latest_value(conn, "US.S6.H41_ON_RRP")
    tga = _latest_value(conn, "US.S6.H41_TGA")
    nl_calc = (assets - on_rrp - tga) / 1000.0
    assert abs(nl - nl_calc) <= 0.05
    assert abs(ev5["features"]["identities"]["net_liquidity_residual_usd_bn"]) <= 0.05

    # Current account = receipts - payments within USD 1bn
    ca = _latest_value(conn, "US.S5.CURRENT_ACCOUNT")
    rec = _latest_value(conn, "US.S5.CA_RECEIPTS")
    pay = _latest_value(conn, "US.S5.CA_PAYMENTS")
    ca_resid = ca - (rec - pay)
    assert abs(ca_resid) <= 1000.0
    _, ev4 = _latest(conn, "US.V4.EXTERNAL")
    assert abs(ev4["features"]["identities"]["current_account_residual_usd_m"] - ca_resid) < 1e-6
    gdp_n = _latest_value(conn, "US.S1.GDP_NOMINAL")
    assert abs(ca / gdp_n * 100.0 - ev4["features"]["dimensions"]["current_account"]["value"]) < 0.01

    # Synthetic faults: a break in either side is detected, not hidden.
    book = _copy_book(conn)
    _set_last(book, "US.S6.H41_TOTAL_LIABC", liabc + 2.0)
    res5 = v5_balance_sheet(book, "2026-12-24")
    assert res5["features"]["identities"]["assets_minus_liabilities_capital_usd_m"] == -2.0
    assert res5["features"]["composition"]["fault"] is True

    book = _copy_book(conn)
    _set_last(book, "US.S1.GDP_CONSUMPTION", comp[0] + 0.5)
    res1 = v1_growth(book, "2026-12-24")
    assert res1["features"]["identities"]["gdp_contribution_residual_pp"] == round(residual - 0.5, 3)
    assert res1["features"]["composition"]["fault"] is True

    book = _copy_book(conn)
    _set_last(book, "US.S5.CA_PAYMENTS", pay + 500.0)
    res4 = v4_external(book, "2026-12-24")
    assert abs(res4["features"]["identities"]["current_account_residual_usd_m"] - (ca_resid + 500.0)) < 1e-6


# ---------------------------------------------------------------- rules on the store


def test_growth_rule():
    conn = _db()
    row, ev = _latest(conn, "US.V1.GROWTH")
    f = ev["features"]
    assert row["label"] == "High"
    assert row["trial_id"] == "RT-US-008-P1-1"
    dims = f["dimensions"]
    assert list(dims) == ["output", "income", "jobs", "slack", "claims", "hours", "productivity"]
    for d in dims.values():
        assert d["label"] in ("Low", "Mid", "High")
        assert len(d["changes"]) == 4
    assert dims["output"]["value"] == 4.3 and dims["output"]["percentile"] == 80.0
    assert dims["jobs"]["value"] == 47.0 and dims["jobs"]["label"] == "Low"
    assert dims["slack"]["value"] == 4.0 and dims["slack"]["label"] == "Mid"
    assert "note" not in dims["slack"]
    assert dims["claims"]["label"] == "Low"
    assert dims["claims"]["value_text"] == "lowest in 10 years"
    assert f["composition"]["sum"] == 4.25 and f["composition"]["gdp"] == 4.3
    assert f["composition"]["residual"] == 0.05 and f["composition"]["fault"] is False
    assert len(f["composition"]["parts"]) == 4
    assert [x["id"] for x in f["flags"]] == [f"F{i}" for i in range(1, 10)]
    assert not any(x["active"] for x in f["flags"])
    assert [l["kind"] for l in f["links"]] == ["hypothesis", "hypothesis", "identity"]
    assert f["sahm_gap"] == -0.033
    assert ev["missing"] == ["US.S1.PARTICIPATION", "US.S1.INDUSTRIAL_PRODUCTION"]
    assert "terms" in ev["missing_reasons"]["ISM"]

    # A low unemployment rate prints the note that tells the reader what Low means here.
    book = _copy_book(conn)
    for i in range(1, 13):
        d, p, _v = book.rows["US.S1.UNRATE"][-i][:3]
        rest = book.rows["US.S1.UNRATE"][-i][3:]
        book.rows["US.S1.UNRATE"][-i] = (d, p, 3.0) + rest
    res = v1_growth(book, "2026-12-24")
    assert res["features"]["dimensions"]["slack"]["label"] == "Low"
    assert res["features"]["dimensions"]["slack"]["note"] == "Low rate, little slack"


def test_balance_sheet_rule():
    conn = _db()
    row, ev = _latest(conn, "US.V5.BALANCE_SHEET")
    f = ev["features"]
    assert row["label"] == "Mid"
    assert row["trial_id"] == "RT-US-012-P1-1"
    dims = f["dimensions"]
    assert list(dims) == ["total_assets", "treasuries", "reserves", "reverse_repo_total",
                          "treasury_account", "net_liquidity"]
    assert abs(dims["total_assets"]["value"] - 6749.7) < 0.05
    assert abs(dims["reserves"]["value"] - 2919.5) < 0.05
    assert abs(dims["treasury_account"]["value"] - 924.4) < 0.05
    assert dims["treasury_account"]["label"] == "High"
    assert abs(dims["net_liquidity"]["value"] - 5815.4) < 0.05
    for d in dims.values():
        assert d["unit"] == "USD bn"
        assert len(d["changes"]) == 4
    assert f["definition_trap"] == ("Two reverse repo figures exist. The total, 339.5, includes foreign "
                                    "central banks. Net liquidity uses the overnight facility only, 9.9.")
    assert abs(f["legs"]["mbs"]["value_bn"] - 1869.4) < 0.05
    assert abs(f["legs"]["mbs"]["yoy_pct"] + 8.96) < 0.05
    assert f["legs"]["cic"]["label_word"] == "High"
    assert abs(f["legs"]["on_rrp"]["value_bn"] - 9.9) < 0.05
    flags = {x["id"]: x for x in f["flags"]}
    assert set(flags) == {"F1", "F2", "F3"}
    assert flags["F1"]["active"] is False and flags["F2"]["active"] is False
    assert flags["F3"]["active"] is True and flags["F3"]["value"] == 9.9
    assert f["composition"]["residual_usd_m"] == 0.0 and f["composition"]["fault"] is False
    assert abs(f["composition"]["other_assets_bn"] - 273.6) < 0.05


def test_external_rule():
    conn = _db()
    row, ev = _latest(conn, "US.V4.EXTERNAL")
    f = ev["features"]
    assert row["label"] == "High"
    assert row["trial_id"] == "RT-US-011-P1-1"
    dims = f["dimensions"]
    assert list(dims) == ["dollar_broad", "dollar_afe", "dollar_eme", "trade_balance",
                          "current_account", "tic_holdings"]
    assert dims["dollar_broad"]["value"] == 125.88
    assert dims["dollar_broad"]["label"] == "High"
    assert dims["dollar_broad"]["percentile"] == 94.8
    ch3 = next(c for c in dims["dollar_broad"]["changes"] if c["label"] == "3m")
    assert abs(ch3["value"] - 5.47) < 0.02
    assert dims["dollar_afe"]["label"] == "High" and dims["dollar_eme"]["label"] == "High"
    assert dims["trade_balance"]["value_bn"] == -1204.1
    assert dims["current_account"]["value_bn"] == -1448.2
    assert abs(dims["current_account"]["value"] + 4.38) < 0.05
    assert abs(dims["tic_holdings"]["value"] - 9326.0) < 0.05
    assert dims["tic_holdings"]["window"] == "6.8y"
    flags = {x["id"]: x for x in f["flags"]}
    assert flags["F1"]["active"] is True and flags["F2"]["active"] is False
    assert flags["F3"]["active"] is True and flags["F4"]["active"] is False
    assert ev["missing"] == ["US.S6.FX_FORWARD", "US.S6.UST_10Y_GAP", "US.S5.NET_INVESTMENT_POSITION"]
    assert ev["missing_reasons"]["US.S6.FX_FORWARD"] == "missing: no free source"
    assert [l["kind"] for l in f["links"]] == ["identity", "hypothesis", "identity", "association"]


def test_pages_held():
    """Page layouts are held for the new UI/UX spec: the five configs stay not built."""
    for name in ("US.OBJ.GROWTH", "US.OBJ.POLICY", "US.OBJ.BALANCE_SHEET", "US.OBJ.EXTERNAL",
                 "US.OBJ.EQUITY_ENV"):
        cfg = tomllib.loads((OBJDIR / f"{name}.toml").read_text(encoding="utf-8"))
        assert cfg["state"] == "not_built", name
    live = sorted(json.loads((DATA / "objects" / "live.json").read_text()))
    assert live == ["US.OBJ.INFLATION", "US.OBJ.RATES"]
    board = json.loads((DATA / "board.json").read_text())
    assert board["status"]["objects_live"] == 2 and board["status"]["objects_not_built"] == 25
