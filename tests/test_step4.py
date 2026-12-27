"""Step 4 tests: TEST-ADAPTER-PRIMARY, TEST-US-TIC, TEST-GOLDEN (first part).

All three run on recorded fixtures in tests/fixtures; no test in this file uses the network.
Normative spec: BUILD_CONTRACT.md section 5 step 4, OPEN-R03, Q2, Q6.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from desk import adapters, config, pipeline, rules

REPO = Path(__file__).resolve().parent.parent
FIX = REPO / "tests" / "fixtures"
DATA = REPO / "site" / "public" / "data"


def _fixtures():
    h41 = adapters.parse_h41_xml((FIX / "h41_struct.xml").read_bytes(), (FIX / "h41_data.xml").read_bytes())
    h10 = adapters.parse_h10_xml((FIX / "h10_struct.xml").read_bytes(), (FIX / "h10_data.xml").read_bytes())
    dol = adapters.parse_dol_claims_pdf((FIX / "dol_claims.pdf").read_bytes())
    s5 = adapters.parse_tic_slt5((FIX / "tic_slt5.html").read_text(encoding="utf-8"))
    s3 = adapters.parse_tic_slt3((FIX / "tic_slt3.html").read_text(encoding="utf-8"))
    old = adapters.parse_tic_mfhhis01((FIX / "tic_mfhhis01.txt").read_text(encoding="utf-8"))
    return h41, h10, dol, s5, s3, old


def test_adapter_primary():
    """TEST-ADAPTER-PRIMARY: description-resolved codes, golden primary values, parallel routes."""
    (h41_rows, h41_codes), (h10_rows, h10_codes), dol, _s5, _s3, _old = _fixtures()
    assert dict(h41_rows["total_assets"])["2026-12-16"] == 6749679.0
    assert h41_codes["total_assets"]["code"] == "RESPPA_N.WW"
    assert h41_codes["treasuries"]["description"] == "U.S. Treasury securities"
    assert h41_codes["on_rrp"]["code"] == "RESPPLLRD_N.WW"
    assert dict(h41_rows["treasuries"])["2026-12-16"] == 4606635.0
    assert dict(h41_rows["tga"])["2026-12-16"] == 924399.0
    assert dict(h10_rows["broad"])["2026-12-18"] == 125.8799
    assert h10_codes["broad"] == {"code": "JRXWTFB_N.B", "description": "Nominal Broad Dollar Index",
                                  "unit": "Index: 1997 Jan = 100"}
    assert h10_codes["cny"]["code"] == "RXI_N.B.CH"
    assert len(dol) == 54
    assert dol[-1] == ("2026-12-19", None, 181.0, "ok", None)
    assert dol[-1][2] * 1000 == 181000  # seasonally adjusted initial claims, persons

    # Every description text is asserted on every run; a missing text fails closed.
    struct = (FIX / "h41_struct.xml").read_bytes()
    data = (FIX / "h41_data.xml").read_bytes()
    assert adapters.parse_h41_xml(struct, data)[0] == h41_rows
    with pytest.raises(RuntimeError, match="OPEN-R03"):
        adapters.parse_h10_xml((FIX / "h10_struct.xml").read_bytes().replace(b"Nominal Broad Dollar Index", b"X"),
                               (FIX / "h10_data.xml").read_bytes())

    # Parallel running: FRED stays system_of_record, redistributable stays false (Q6 default deny).
    reg = config.series_by_id()
    for sid in ("US.S4.FED_ASSETS_H41", "US.S5.DOLLAR_BROAD_H10", "US.S2.CLAIMS_DOL"):
        assert reg[sid]["system_of_record"] is False
        assert reg[sid]["redistributable"] is False
        assert "parallel_since" in reg[sid]
    for sid in ("US.S4.FED_ASSETS", "US.S5.DOLLAR_BROAD", "US.S2.CLAIMS"):
        assert reg[sid]["system_of_record"] is True
        assert reg[sid]["redistributable"] is False

    # OPEN-R03: resolved series codes recorded in the registry at first fetch.
    db = REPO / "data" / "desk.sqlite"
    if db.exists():
        conn = sqlite3.connect(db)
        conn.row_factory = sqlite3.Row
        codes = {r["series_id"]: r["code"] for r in conn.execute(
            "SELECT series_id, code FROM source_code_log WHERE source='Fed H.4.1'")}
        assert codes["US.S4.FED_ASSETS_H41"] == "RESPPA_N.WW"
        assert codes["US.S6.H41_TREASURIES"] == "RESPPALGUM_N.WW"
        assert codes["US.S6.H41_ON_RRP"] == "RESPPLLRD_N.WW"
        codes10 = {r["series_id"]: r["code"] for r in conn.execute(
            "SELECT series_id, code FROM source_code_log WHERE source='Fed H.10'")}
        assert codes10["US.S5.DOLLAR_BROAD_H10"] == "JRXWTFB_N.B"
        # Frozen rule hashes remain unchanged.
        frozen = {
            "US.T1.GROWTH_SLACK": "f11864dc583dbf595731d41389e4770e49e987e44f10940919d11f24b094f4bc",
            "US.T2.INFLATION": "89bc49908553825aec8c3cd2ec1547c8622d71a7600fdef94d6bd48a6be12332",
            "US.T3.POLICY_LIQUIDITY": "0990aacd388a12a241e39f9be720f606d90151e87c73cca9f6fe284e0adaa739",
            "US.T4.EXTERNAL": "bf85984877ae80cc498063ac031cf00ca104b1475ff4bb74ef639c4110538f9f",
            "US.T5.MARKET_PRICING": "04db2a69734967943574c9f0b9e5dad266698873572acb8b8ba17e7fe504dc31",
            "US.R1.RATES": "0424e71f5720ec7ea86f468802b088dbbb0e00f256053dbd259b4206adfe5683",
        }
        by_id = {r["id"]: r for r in rules.RULES + rules.OBJECT_RULES}
        for rid, sha in frozen.items():
            assert rules.rule_hash(by_id[rid]) == sha, rid
        got = conn.execute("SELECT definition_sha256 FROM state_rule WHERE rule_id='US.T3.POLICY_LIQUIDITY' "
                           "ORDER BY version DESC LIMIT 1").fetchone()
        assert got and got["definition_sha256"] == frozen["US.T3.POLICY_LIQUIDITY"]


def test_us_tic():
    """TEST-US-TIC: TIC leg present with October 2026; old basis separate with a break marker."""
    _s5, s3, old = _fixtures()[3:]
    assert dict((d, v) for d, _, v, _, _ in s3["tic_total"])["2026-10-01"] == 9326.013
    assert dict((d, v) for d, _, v, _, _ in _fixtures()[3]["tic_total_slt5"])["2026-10-01"] == 9326.0
    assert max(d for d, _, _, _, _ in old["tic_old_basis"]) < "2020-01-01"
    reg = config.series_by_id()
    assert "2020-01" in reg["US.S6.TIC_OLD_BASIS"]["breaks"]
    assert "never joined" in reg["US.S6.TIC_OLD_BASIS"]["breaks"]

    rates_p = DATA / "rates.json"
    if not rates_p.exists():
        pytest.skip("rates.json not exported yet")
    doc = json.loads(rates_p.read_text(encoding="utf-8"))
    legs = {l["series_id"]: l for l in doc["legs"]}
    assert "US.S6.TIC_TOTAL" in legs and "US.S6.H41_TREASURIES" in legs
    assert legs["US.S6.TIC_TOTAL"]["latest_date"] == "2026-10-01"
    assert legs["US.S6.TIC_TOTAL"]["latest_value"] == 9326.013
    assert legs["US.S6.H41_TREASURIES"]["latest_date"] == "2026-12-16"
    assert legs["US.S6.H41_TREASURIES"]["latest_value"] == 4606635.0
    assert legs["US.S6.TIC_OLD_BASIS"]["break_marker"] and "2020-01" in legs["US.S6.TIC_OLD_BASIS"]["break_marker"]
    assert legs["US.S6.TIC_OLD_BASIS"]["latest_date"] < "2020-01-01"
    for sid in ("US.S6.TIC_TOTAL", "US.S6.TIC_OLD_BASIS", "US.S6.H41_TREASURIES"):
        assert legs[sid]["source_url"].startswith("https://")
    reasons = " ".join(m["reason"] for m in doc["missing_legs"])
    assert "Treasury TIC major foreign holders" not in reasons
    assert "No primary H.4.1 adapter is wired" not in reasons
    assert "Credit spreads" in " ".join(m["leg"] for m in doc["missing_legs"])


def test_golden(monkeypatch):
    """TEST-GOLDEN first part: Fed rows, dollar rows, claims row from recorded snapshots only."""
    def no_network(*args, **kwargs):
        raise AssertionError("golden test must not use the network")

    monkeypatch.setattr(adapters.httpx.Client, "get", no_network)
    (h41, h41_codes), (h10, h10_codes), dol, s5, s3, old = _fixtures()

    # Fed rows, H.4.1 table 5 Wednesday levels, USD million.
    assert dict(h41["total_assets"])["2026-12-16"] == 6749679.0
    assert dict(h41["treasuries"])["2026-12-16"] == 4606635.0
    assert dict(h41["mbs"])["2026-12-16"] == 1869402.0
    assert dict(h41["reserves"])["2026-12-16"] == 2919473.0
    assert dict(h41["rrp_total"])["2026-12-16"] == 339458.0
    assert dict(h41["on_rrp"])["2026-12-16"] == 9871.0
    assert dict(h41["tga"])["2026-12-16"] == 924399.0
    assert dict(h41["cic"])["2026-12-16"] == 2526909.0
    assert h41_codes["total_assets"]["unit_mult"] == "1000000"

    # Dollar rows, H.10 business day.
    assert dict(h10["broad"])["2026-12-18"] == 125.8799
    assert dict(h10["afe"])["2026-12-18"] == 119.1666
    assert dict(h10["eme"])["2026-12-18"] == 134.4765
    assert dict(h10["cny"])["2026-12-18"] == 6.7030

    # Claims row, DOL seasonally adjusted table, thousands.
    assert len(dol) == 54
    assert dol[0] == ("2025-12-13", None, 224.0, "ok", None)
    assert dol[-1] == ("2026-12-19", None, 181.0, "ok", None)

    # Stored observations match the recorded snapshots where the live build has fetched them.
    db = REPO / "data" / "desk.sqlite"
    if db.exists():
        conn = sqlite3.connect(db)
        conn.row_factory = sqlite3.Row
        got = conn.execute("SELECT value FROM observation WHERE series_id='US.S4.FED_ASSETS_H41' "
                           "AND obs_date='2026-12-16' ORDER BY published_at DESC LIMIT 1").fetchone()
        if got:
            assert got["value"] == 6749679.0
        got = conn.execute("SELECT value FROM observation WHERE series_id='US.S5.DOLLAR_BROAD_H10' "
                           "AND obs_date='2026-12-18' ORDER BY published_at DESC LIMIT 1").fetchone()
        if got:
            assert got["value"] == 125.8799
        got = conn.execute("SELECT value FROM observation WHERE series_id='US.S2.CLAIMS_DOL' "
                           "AND obs_date='2026-12-19' ORDER BY published_at DESC LIMIT 1").fetchone()
        if got:
            assert got["value"] == 181.0
        # Net liquidity history extended from H.4.1, with an append-only backfill trial row.
        first = conn.execute("SELECT MIN(obs_date) FROM observation WHERE series_id='US.S4.NET_LIQ'").fetchone()[0]
        assert first < "2022-04-20"
        trial = conn.execute("SELECT trial_id, vintage_policy FROM rule_trial WHERE trial_id LIKE 'RT-US-003-P4-%' "
                             "ORDER BY trial_id DESC LIMIT 1").fetchone()
        assert trial and "H.4.1" in trial["vintage_policy"]
        # Parallel agreement to published precision on overlapping Wednesdays: H.4.1 total
        # assets against FRED WALCL reconstructed from net liquidity plus ON RRP and TGA.
        a = dict((d, round(v / 1000.0, 1)) for d, v in conn.execute(
            "SELECT obs_date, value FROM observation WHERE series_id='US.S4.FED_ASSETS_H41'"))
        nl = dict(conn.execute("SELECT obs_date, value FROM observation WHERE series_id='US.S4.NET_LIQ'"))
        onrrp = dict(conn.execute("SELECT obs_date, value FROM observation WHERE series_id='US.S4.ON_RRP'"))
        tga = dict(conn.execute("SELECT obs_date, value FROM observation WHERE series_id='US.S4.TGA'"))
        overlap = sorted(set(a) & set(nl) & set(onrrp) & set(tga))
        assert len(overlap) >= 200
        assert all(abs(a[d] - (nl[d] + onrrp[d] + tga[d])) <= 0.11 for d in overlap)
