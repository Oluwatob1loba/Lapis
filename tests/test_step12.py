"""Step 12 contract: TEST-RTDSM-ASOF, TEST-REVISION-SENS, TEST-GOLDEN, TEST-ADAPTER-PRIMARY.

RTDSM adapter tests use a synthetic in-memory XLSX fixture and never use the network.
Replay, revision-sensitivity and golden tests read the local database and export.
"""
from __future__ import annotations

import io
import json
import sqlite3
import zipfile
from pathlib import Path

import pytest

from desk import adapters, rules
from desk.config import series_by_id

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA = REPO / "site" / "public" / "data"
DB = REPO / "data" / "desk.sqlite"
GOLDEN = HERE / "golden" / "us_2026-12.json"

FROZEN = {
    "US.T1.GROWTH_SLACK": "f11864dc583dbf595731d41389e4770e49e987e44f10940919d11f24b094f4bc",
    "US.T2.INFLATION": "89bc49908553825aec8c3cd2ec1547c8622d71a7600fdef94d6bd48a6be12332",
    "US.T3.POLICY_LIQUIDITY": "0990aacd388a12a241e39f9be720f606d90151e87c73cca9f6fe284e0adaa739",
    "US.T4.EXTERNAL": "bf85984877ae80cc498063ac031cf00ca104b1475ff4bb74ef639c4110538f9f",
    "US.T5.MARKET_PRICING": "04db2a69734967943574c9f0b9e5dad266698873572acb8b8ba17e7fe504dc31",
    "US.R1.RATES": "0424e71f5720ec7ea86f468802b088dbbb0e00f256053dbd259b4206adfe5683",
    "US.V2.INFLATION": "84aafb35f3b4361ee61a3b8fae50804228325adcbed3949784adfe6655085aaf",
    "US.V1.GROWTH": "252f3df963d29ab8f9ed6c37377551203b670a7fbbdf75f8fabf27c00276211d",
    "US.V5.BALANCE_SHEET": "e01eda0adbb01ef34d855bb8fc2badbd759f1daa7eff012120ebfeb664e35d41",
    "US.V4.EXTERNAL": "4832e6ce96652a366e8dce12f6e6af25e6f6c7dc6b17ec5847b34e7a20f487d4",
}


def _xlsx(header: list, rows: list[list], corrupt_core: bool = False) -> bytes:
    """Build a small XLSX workbook matching the RTDSM layout, optionally with broken core.xml dates."""
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(header)
    for r in rows:
        ws.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    if not corrupt_core:
        return buf.getvalue()
    z = zipfile.ZipFile(io.BytesIO(buf.getvalue()))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as w:
        for name in z.namelist():
            b = z.read(name)
            if name == "docProps/core.xml":
                b = b.replace(b"<dcterms:created", b"<dcterms:created").replace(
                    b"2026-12-28T00:00:00Z", b"not-a-date")
            w.writestr(name, b)
    return out.getvalue()


def _db():
    if not DB.exists():
        pytest.skip("local database not built")
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def test_adapter_primary_rtdsm():
    """TEST-ADAPTER-PRIMARY (RTDSM part): change-only rows, malformed core.xml, licence flags."""
    content = _xlsx(
        ["", "EMPLOY23M12", "EMPLOY24M1", "EMPLOY24M2"],
        [["2023:12", 100.0, 101.0, 101.0],
         ["2024:01", 200.0, 200.0, 205.0],
         ["2024:02", None, 300.0, 300.0]],
        corrupt_core=True,
    )
    rows = adapters.parse_rtdsm(content, "US.S1.PAYROLLS")
    assert rows == [
        ("2023-12-01", "2023-12-31", 100.0, "ok", None, "assumed"),
        ("2023-12-01", "2024-01-31", 101.0, "ok", None, "assumed"),
        ("2024-01-01", "2023-12-31", 200.0, "ok", None, "assumed"),
        ("2024-01-01", "2024-02-29", 205.0, "ok", None, "assumed"),
        ("2024-02-01", "2024-01-31", 300.0, "ok", None, "assumed"),
    ]
    assert adapters._rtdsm_vintage_date("EMPLOY24M2", "monthly") == "2024-02-29"
    assert adapters._rtdsm_obs_date("2024:Q3", "quarterly") == "2024-07-01"
    assert adapters._rtdsm_vintage_date("ROUTPUT24Q3", "quarterly") == "2024-08-15"

    # Quarterly q/q SAAR conversion within each vintage.
    qcontent = _xlsx(
        ["", "ROUTPUT23Q4", "ROUTPUT24Q1"],
        [["2023:Q3", 100.0, 100.0],
         ["2023:Q4", 101.0, 101.0],
         ["2024:Q1", 102.0, 104.0]],
    )
    qrows = adapters.parse_rtdsm(qcontent, "US.S1.GDP_REAL")
    qmap = {(d, p): v for d, p, v, *_ in qrows}
    assert qmap[("2023-10-01", "2023-11-15")] == pytest.approx(4.0604, abs=0.001)  # (101/100)^4 - 1
    assert qmap[("2024-01-01", "2024-02-15")] == pytest.approx(12.4211, abs=0.001)  # (104/101)^4 - 1

    reg = series_by_id()
    for sid in adapters.RTDSM_FILES:
        assert reg[sid]["vintage_mode"] == "archive"
        assert reg[sid]["license"] == "local_only"
        assert reg[sid]["vintage_source"].startswith("philfed_rtdsm:")


def test_rtdsm_asof():
    """TEST-RTDSM-ASOF: past labels use vintage rows only; no value published after as_of."""
    conn = _db()
    b = rules.Book(conn, vintage=True)
    if not b.vintage_rows.get("US.S1.PAYROLLS"):
        pytest.skip("RTDSM rows not ingested")
    # First published June 2026 payrolls (158984) versus a later revised vintage (158892).
    early = dict(b.upto("US.S1.PAYROLLS", "2026-08-20"))
    late = dict(b.upto("US.S1.PAYROLLS", "2026-10-31"))
    assert early["2026-06-01"] == 158984.0
    assert late["2026-06-01"] == 158892.0
    assert early["2026-06-01"] != late["2026-06-01"]
    # The raw row carries the latest revised value on an earlier assumed publication date,
    # so a latest-vintage replay at 2026-08-20 would leak a future revision.
    raw_rows = [r for r in rules.Book(conn).rows["US.S1.PAYROLLS"]
                if r[0] == "2026-06-01" and r[1] <= "2026-08-20"]
    assert raw_rows and raw_rows[0][2] == 158892.0
    assert early["2026-06-01"] == 158984.0

    for as_of in ("2026-08-20", "2026-10-31"):
        rep = rules.replay_as_of(conn, as_of)
        assert rep, as_of
        for rid, res in rep.items():
            for i in res["inputs"]:
                sid, d = i["series_id"], i["obs_date"]
                if not d or sid not in b.vintage_rows:
                    continue
                used = [r for r in b.vintage_rows[sid] if r[0] == d and r[1] <= as_of]
                assert used and max(r[1] for r in used) <= as_of, (rid, sid, d)
                assert i["value"] == pytest.approx(used[-1][2], abs=0.01), (rid, sid, d)
    # The replay for growth and inflation must agree with the vintage Book on their inputs.
    rep = rules.replay_as_of(conn, "2026-10-31", {"US.T1.GROWTH_SLACK", "US.T2.INFLATION"})
    assert set(rep) == {"US.T1.GROWTH_SLACK", "US.T2.INFLATION"}
    pay = next(i for i in rep["US.T1.GROWTH_SLACK"]["inputs"] if i["series_id"] == "US.S1.PAYROLLS")
    assert pay["value"] == 159044.0


def test_revision_sens():
    """TEST-REVISION-SENS: labels, flags and counts exported; vintage values stay local."""
    conn = _db()
    summary = rules.revision_summary(conn)
    pub = summary["public"]
    assert pub["series_count"] == 4
    assert pub["revised_series_count"] == 4
    assert pub["total_revised_observations"] > 0
    assert pub["flags"][0]["id"] == "RV-1" and pub["flags"][0]["active"] is True
    assert pub["label"] == "First and latest differ."
    assert pub["vintage_values_exported"] is False
    assert "Mixed: PCE latest" in pub["note"]
    for s in summary["series"]:
        assert s["revised_obs_count"] > 0 and s["max_abs_revision"] > 0
        assert s["example_first_value"] != s["example_latest_value"]

    rev_path = DATA / "revisions.json"
    assert rev_path.exists()
    exported = json.loads(rev_path.read_text(encoding="utf-8"))
    assert exported == rules.revision_summary(conn, exported["as_of"])["public"]
    blob = rev_path.read_text(encoding="utf-8")
    for s in summary["series"]:
        assert str(s["example_first_value"]) not in blob
        assert str(s["example_latest_value"]) not in blob

    infl_path = DATA / "objects" / "US.OBJ.INFLATION.json"
    if infl_path.exists():
        doc = json.loads(infl_path.read_text(encoding="utf-8"))
        q6 = next(l for l in doc["eight_lines"] if l["id"] == "q6")
        assert "First and latest differ." in q6["text"]
        assert q6["words"] <= doc["word_budget"] and q6["words"] <= doc["line_words_max"]
        assert doc["revisions"] == rules.revision_summary(conn, doc["revisions"]["as_of"])["public"]
        revisions_line = next(x for x in doc["certainty"] if x["label"] == "revisions")
        assert "4 of 4" in revisions_line["text"]


def test_claims_history():
    """OPEN-R01: DOL national SA weekly claims history parses and stores without overwriting."""
    xml = b"""<r539cyNational rundate="12/28/2026">
    <week><weekEnded>01/04/2025</weekEnded><InitialClaims><SA>206,000</SA></InitialClaims></week>
    <week><weekEnded>01/11/2025</weekEnded><InitialClaims><SA>&#160;</SA></InitialClaims></week>
    <week><weekEnded>01/18/2025</weekEnded><InitialClaims><SA>223,000</SA></InitialClaims></week>
    </r539cyNational>"""
    rows = adapters.parse_dol_claims_history(xml, min_rows=2)
    assert rows == [
        ("2025-01-04", "2025-01-09", 206.0, "ok", None, "assumed"),
        ("2025-01-18", "2025-01-23", 223.0, "ok", None, "assumed"),
    ]
    conn = _db()
    n = conn.execute("SELECT COUNT(*) FROM observation WHERE series_id='US.S2.CLAIMS_DOL' "
                     "AND origin='dol_history'").fetchone()[0]
    assert n >= 3000, n
    latest = conn.execute("SELECT obs_date, value FROM observation WHERE series_id='US.S2.CLAIMS_DOL' "
                          "AND origin='dol_history' ORDER BY obs_date DESC LIMIT 1").fetchone()
    assert latest["obs_date"] == "2026-11-28" and latest["value"] == 181.0


def test_golden():
    """TEST-GOLDEN: all twelve golden values from 04_US.md section 9, plus frozen hashes."""
    gold = json.loads(GOLDEN.read_text(encoding="utf-8"))
    conn = _db()
    for item in gold["values"]:
        obs = conn.execute(
            "SELECT value FROM observation WHERE series_id=? AND obs_date=? ORDER BY published_at DESC LIMIT 1",
            (item["series_id"], item["obs_date"]),
        ).fetchone()
        assert obs is not None, item["id"]
        value = obs["value"]
        if item.get("derived") == "pce_core_yoy":
            prior = conn.execute(
                "SELECT value FROM observation WHERE series_id=? AND obs_date=? ORDER BY published_at DESC LIMIT 1",
                (item["series_id"], gold["derived"]["pce_core_yoy"]["denominator"]),
            ).fetchone()
            assert prior is not None
            value = (value / prior["value"] - 1.0) * 100.0
        value *= item.get("scale", 1.0)
        assert abs(value - item["value"]) <= item["tolerance"], (item["id"], value, item["value"])

    by_id = {r["id"]: r for r in rules.RULES + rules.OBJECT_RULES}
    for rid, sha in FROZEN.items():
        assert rules.rule_hash(by_id[rid]) == sha, rid
