"""Step 2 tests: publication dates and calendar lookup (P-1, return 01 sections 1.1 and 1.2).

Pack names kept: TEST-US-PUBDATE, TEST-US-GAP-MONTH, TEST-ST-MIGRATION.
"""
from __future__ import annotations

import json
import shutil
import sqlite3
from datetime import date
from pathlib import Path

from desk import config, migrate, pipeline, rules
from desk.rules import Book

REPO = Path(__file__).resolve().parent.parent
DB = REPO / "data" / "desk.sqlite"
SCHEMA = (REPO / "desk" / "schema.sql").read_text(encoding="utf-8")
STATE_COLS = ("rule_id, rule_version, entity, as_of, data_cutoff, computed_at, record_kind, "
              "label, inputs_hash, evidence, rule_sha256")
FROZEN_HASHES = {
    "US.T1.GROWTH_SLACK": "f11864dc583dbf595731d41389e4770e49e987e44f10940919d11f24b094f4bc",
    "US.T2.INFLATION": "89bc49908553825aec8c3cd2ec1547c8622d71a7600fdef94d6bd48a6be12332",
    "US.T3.POLICY_LIQUIDITY": "0990aacd388a12a241e39f9be720f606d90151e87c73cca9f6fe284e0adaa739",
    "US.T4.EXTERNAL": "bf85984877ae80cc498063ac031cf00ca104b1475ff4bb74ef639c4110538f9f",
    "US.T5.MARKET_PRICING": "04db2a69734967943574c9f0b9e5dad266698873572acb8b8ba17e7fe504dc31",
    "US.R1.RATES": "0424e71f5720ec7ea86f468802b088dbbb0e00f256053dbd259b4206adfe5683",
}


def _book(series: dict[str, list[tuple[str, float]]]) -> Book:
    b = Book.__new__(Book)
    b.rows = {sid: [(d, d, float(v)) for d, v in rows] for sid, rows in series.items()}
    return b


def _latest_count(conn: sqlite3.Connection) -> int:
    return conn.execute("SELECT COUNT(*) FROM observation").fetchone()[0]


def _state_rows(conn: sqlite3.Connection) -> list[tuple]:
    return [tuple(r) for r in conn.execute(
        f"SELECT {STATE_COLS} FROM state_record ORDER BY rule_id, as_of, trial_id")]


def _hashes(conn: sqlite3.Connection) -> dict[str, str]:
    return {r["rule_id"]: r["definition_sha256"]
            for r in conn.execute("SELECT rule_id, definition_sha256 FROM state_rule")}


def test_us_pubdate():
    """TEST-US-PUBDATE: November 2026 core PCE is absent at as-of 15 December and present at
    23 December; publication dates carry a basis and never a formula on new fetches."""
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    book = Book(conn)
    r15 = rules.t2_inflation(book, "2026-12-15")
    r23 = rules.t2_inflation(book, "2026-12-23")
    pce15 = [i for i in r15["inputs"] if i["series_id"] == "US.S3.PCE_CORE"]
    pce23 = [i for i in r23["inputs"] if i["series_id"] == "US.S3.PCE_CORE"]
    assert pce15 and pce15[0]["obs_date"] == "2026-10-01"
    assert pce23 and pce23[0]["obs_date"] == "2026-11-01"
    row = conn.execute(
        "SELECT published_at, published_basis, period_end FROM observation "
        "WHERE series_id='US.S3.PCE_CORE' AND obs_date='2026-11-01'"
    ).fetchone()
    assert tuple(row) == ("2026-12-23", "calendar", "2026-11-30")

    cols = {r["name"] for r in conn.execute("PRAGMA table_info(observation)")}
    assert {"published_basis", "period_end"} <= cols
    assert conn.execute("SELECT COUNT(*) FROM observation WHERE published_basis IS NULL OR period_end IS NULL").fetchone()[0] == 0
    bases = {r[0] for r in conn.execute("SELECT DISTINCT published_basis FROM observation")}
    assert bases <= {"observed", "calendar", "assumed"}
    cal = migrate.calendar_lookup(conn)
    assert ("BEA", "Personal Income and Outlays", "2026-11-30") in cal
    assert len(cal) >= 538
    # 1966-2010 BLS Employment Situation calendar file
    assert cal[("BLS", "Employment Situation", "2005-11-30")][0] == "2005-12-02"
    assert cal[("BLS", "Employment Situation", "2005-11-30")][1] == "calendar"

    # New fetches: calendar date when known, first-seen date otherwise, never a formula
    reg = config.series_by_id()
    pub, basis = pipeline._resolve_row(conn, "US.S3.PCE_CORE", "2026-11-01", 131.71, reg["US.S3.PCE_CORE"], cal)
    assert (pub, basis) == ("2026-12-23", "calendar")
    pub2, basis2 = pipeline._resolve_row(conn, "US.S3.CPI_CORE", "2026-12-01", 300.0, reg["US.S3.CPI_CORE"], {})
    assert (pub2, basis2) == (config.TODAY, "observed")
    assert "published_at is None" in (REPO / "desk" / "adapters.py").read_text(encoding="utf-8")


def test_us_gap_month():
    """TEST-US-GAP-MONTH: with October 2025 missing, core CPI ann3m for January 2026 is missing.
    Calendar lookup never shifts the window by list position (U5)."""
    def month_series(start, end, value, skip=()):
        sy, sm = int(start[:4]), int(start[5:7])
        ey, em = int(end[:4]), int(end[5:7])
        out, y, m = [], sy, sm
        while (y, m) <= (ey, em):
            ym = f"{y:04d}-{m:02d}"
            if ym not in skip:
                out.append((f"{ym}-01", value))
            m += 1
            if m == 13:
                y, m = y + 1, 1
        return out

    cpi = month_series("2023-01", "2026-01", 100.0, skip=("2025-10",))
    pce = month_series("2023-01", "2026-01", 100.0)
    be = [("2026-01-" + f"{i % 28 + 1:02d}", 2.4) for i in range(120)]
    b = _book({"US.S3.CPI_CORE": cpi, "US.S3.PCE_CORE": pce, "US.S6.BREAKEVEN_10Y": be})
    r = rules.t2_inflation(b, "2026-01-31")
    cpi_input = [i for i in r["inputs"] if i["series_id"] == "US.S3.CPI_CORE"]
    assert not cpi_input
    assert "US.S3.CPI_CORE" in r["missing"]
    assert r["missing_reasons"]["US.S3.CPI_CORE"] == "base month not published (lapse in appropriations)"
    assert r["gap_months"]["US.S3.CPI_CORE"] == "2025-10"

    # With an earlier gap as well, ann3m still uses October 2025 exactly (not obs[-4])
    cpi2 = month_series("2023-01", "2026-01", 100.0, skip=("2025-05",))
    cpi2 = [(d, 120.0 if d == "2025-10-01" else v) for d, v in cpi2]
    b2 = _book({"US.S3.CPI_CORE": cpi2, "US.S3.PCE_CORE": pce, "US.S6.BREAKEVEN_10Y": be})
    r2 = rules.t2_inflation(b2, "2026-01-31")
    ci = next(i for i in r2["inputs"] if i["series_id"] == "US.S3.CPI_CORE")
    assert ci["feature"]["m3_month"] == "2025-10"
    assert ci["feature"]["ann3m"] == round(((100.0 / 120.0) ** 4 - 1.0) * 100.0, 2)
    assert ci["feature"]["yoy"] == 0.0
    assert rules._month_before("2026-01", 3) == "2025-10"
    assert rules._month_before("2026-01", 12) == "2025-01"


def test_st_migration(tmp_path):
    """TEST-ST-MIGRATION: latest-value row count unchanged; no state record edited;
    all frozen hashes identical. Also checks P-1 migration, new trial rows and month-end stability."""
    assert DB.exists()
    tmp_db = tmp_path / "desk.sqlite"
    shutil.copy(DB, tmp_db)
    conn = sqlite3.connect(tmp_db)
    conn.row_factory = sqlite3.Row
    before_count = _latest_count(conn)
    before_state = _state_rows(conn)
    before_hashes = _hashes(conn)
    for rid, sha in FROZEN_HASHES.items():
        assert before_hashes[rid] == sha

    res = migrate.migrate(conn, db_path=tmp_db, do_backup=True)
    assert res["observations"] == before_count and res["calendar_rows"] >= 538
    backups = list(migrate.BACKUP_DIR.glob("desk_pre_step2_*.sqlite"))
    assert backups

    assert _latest_count(conn) == before_count
    assert _state_rows(conn) == before_state
    assert _hashes(conn) == before_hashes
    assert all(r["published_basis"] in ("observed", "calendar", "assumed") and r["period_end"]
               for r in conn.execute("SELECT published_basis, period_end FROM observation"))
    row = conn.execute(
        "SELECT published_at, published_basis FROM observation "
        "WHERE series_id='US.S3.PCE_CORE' AND obs_date='2026-11-01'"
    ).fetchone()
    assert tuple(row) == ("2026-12-23", "calendar")

    # New trial rows and append-only mid-month replay records (step 2 item 4)
    trials = pipeline.record_trials(conn)
    assert trials["US.T2.INFLATION"].startswith("RT-US-002-P1-")
    trow = conn.execute("SELECT vintage_policy, outcome FROM rule_trial WHERE trial_id=?",
                        (trials["US.T2.INFLATION"],)).fetchone()
    assert "calendar" in trow["vintage_policy"] and trow["outcome"] == "evaluated"
    as_ofs = pipeline.midmonth_replay(conn, trials["US.T2.INFLATION"])
    assert len(as_ofs) > 200
    replay = conn.execute("SELECT COUNT(*) FROM state_record WHERE record_kind='trial_replay' "
                          "AND trial_id LIKE 'RT-US-002-P1-%'").fetchone()[0]
    assert replay > 200
    after_state = _state_rows(conn)
    assert all(r in after_state for r in before_state)

    # Publication-date migration alone: 0 month-end inflation labels move
    # (HY4 replay: 0 of 198 month-ends move at a 58-day lag).
    backups = sorted(migrate.BACKUP_DIR.glob("desk_pre_step2_*.sqlite"), key=lambda p: p.stat().st_mtime)
    old_conn = sqlite3.connect(backups[-1])
    old_conn.row_factory = sqlite3.Row
    old_book, new_book = Book(old_conn), Book(conn)
    month_ends = [r["as_of"] for r in conn.execute(
        "SELECT as_of FROM state_record WHERE rule_id='US.T2.INFLATION' AND trial_id='' "
        "AND record_kind='rule' ORDER BY as_of")]
    moved = [(d, rules.t2_inflation(old_book, d)["label"], rules.t2_inflation(new_book, d)["label"])
             for d in month_ends
             if rules.t2_inflation(old_book, d)["label"] != rules.t2_inflation(new_book, d)["label"]]
    assert moved == [], moved
    old_conn.close()
    conn.close()
