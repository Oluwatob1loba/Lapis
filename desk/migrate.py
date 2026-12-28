"""P-1 publication-date schema and migration (step 2, return 01 section 1.1).

Observation dates used to be a formula (obs_date plus 40, 100 or 0 days). This module
adds published_basis and period_end, creates release_calendar, seeds agency calendar
dates from config/release_calendar.json, and rewrites old formula rows in one transaction
after a copy of the database file. Publication dates are never invented from a formula
on new fetches either: see pipeline._store_chunks.
"""
from __future__ import annotations

import calendar
import json
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from . import store
from .config import CONFIG, DATA, DB_PATH, series_by_id, utcnow
from .rules import period_end as period_end_of

CALENDAR_FILE = CONFIG / "release_calendar.json"
BACKUP_DIR = DATA / "backups"

RELEASE_FOR = {
    "US.S1.PAYROLLS": ("BLS", "Employment Situation"),
    "US.S1.UNRATE": ("BLS", "Employment Situation"),
    "US.S3.EARNINGS": ("BLS", "Employment Situation"),
    "US.S3.PCE_CORE": ("BEA", "Personal Income and Outlays"),
    "US.S3.PCE_HEADLINE": ("BEA", "Personal Income and Outlays"),
}

# Safe assumed dates, at or after the true agency release date. Never used to estimate a lag.
# BLS monthly 15th of the following month is an ASSUMPTION (return 01 section 1.1), confirmed
# against the 1966-2010 Philadelphia Fed release-date file: CPI and Employment Situation both
# land before the 15th of the following month. PCE history uses the last day of the following
# month as directed; the one known calendar date (November 2026, 23 December) comes first.
BLS_15TH = {"US.S1.PAYROLLS", "US.S1.UNRATE", "US.S3.CPI_CORE",
            "US.S3.CPI_HEADLINE", "US.S3.CPI_FOOD", "US.S3.CPI_ENERGY",
            "US.S3.CPI_CORE_GOODS", "US.S3.CPI_CORE_SERVICES", "US.S3.CPI_SHELTER",
            "US.S3.EARNINGS", "US.S1.HOURS_WEEKLY"}
MONTH_END_FOLLOWING = {"US.S3.PCE_CORE", "US.S3.PCE_HEADLINE", "US.S1.GDP_REAL",
                       "US.S1.GDP_CONSUMPTION", "US.S1.GDP_INVESTMENT", "US.S1.GDP_GOVERNMENT",
                       "US.S1.GDP_NET_EXPORTS", "US.S1.GDI_REAL", "US.S1.REAL_INCOME_LESS_TRANSFERS",
                       "US.S1.REAL_CONSUMPTION", "US.S5.TRADE_EXPORTS", "US.S5.TRADE_IMPORTS",
                       "US.S5.CURRENT_ACCOUNT", "US.S5.CA_RECEIPTS", "US.S5.CA_PAYMENTS",
                       "US.S1.GDP_NOMINAL", "US.S7.CORP_PROFITS"}
# Safe assumed dates for releases that land in the second month after the period (lag about 35 days).
BLS_15TH_2M = {"US.S1.JOLTS_OPENINGS_RATE"}
QUARTER_END_2M = {"US.S1.PRODUCTIVITY"}


def ensure_schema(conn: sqlite3.Connection) -> None:
    """Add step 2 columns to an existing database and create release_calendar."""
    obs_cols = {r["name"] for r in conn.execute("PRAGMA table_info(observation)")}
    if "published_basis" not in obs_cols:
        conn.execute("ALTER TABLE observation ADD COLUMN published_basis TEXT NOT NULL DEFAULT 'assumed'")
    if "period_end" not in obs_cols:
        conn.execute("ALTER TABLE observation ADD COLUMN period_end TEXT")
    sr_cols = {r["name"] for r in conn.execute("PRAGMA table_info(state_record)")}
    sr_pk = {r["name"] for r in conn.execute("PRAGMA table_info(state_record)") if r["pk"]}
    if "trial_id" not in sr_cols or "trial_id" not in sr_pk:
        # Rebuild with trial_id in the primary key so every re-run appends new state records.
        conn.execute("DROP VIEW IF EXISTS v_state_current")
        conn.execute("DROP TABLE IF EXISTS state_record_new")
        conn.execute(
            """CREATE TABLE state_record_new (
                 rule_id TEXT, rule_version TEXT, entity TEXT, as_of TEXT, data_cutoff TEXT,
                 computed_at TEXT, record_kind TEXT, label TEXT, inputs_hash TEXT,
                 evidence TEXT, rule_sha256 TEXT, trial_id TEXT NOT NULL DEFAULT '',
                 PRIMARY KEY (rule_id, rule_version, entity, as_of, trial_id))"""
        )
        cols = ("rule_id, rule_version, entity, as_of, data_cutoff, computed_at, record_kind, "
                "label, inputs_hash, evidence, rule_sha256")
        conn.execute(f"INSERT INTO state_record_new SELECT {cols}, "
                     + ("COALESCE(trial_id, '')" if "trial_id" in sr_cols else "''")
                     + " FROM state_record")
        conn.execute("DROP TABLE state_record")
        conn.execute("ALTER TABLE state_record_new RENAME TO state_record")
    conn.execute(
        """CREATE VIEW IF NOT EXISTS v_state_current AS
           SELECT s.* FROM state_record s
           WHERE s.record_kind='rule' AND s.trial_id = (
             SELECT s2.trial_id FROM state_record s2
             WHERE s2.rule_id=s.rule_id AND s2.rule_version=s.rule_version AND s2.entity=s.entity
               AND s2.as_of=s.as_of AND s2.record_kind='rule'
             ORDER BY (s2.trial_id=''), s2.trial_id DESC, s2.computed_at DESC LIMIT 1
           )"""
    )
    rt_cols = {r["name"] for r in conn.execute("PRAGMA table_info(rule_trial)")}
    if "input_fingerprint" not in rt_cols:
        conn.execute("ALTER TABLE rule_trial ADD COLUMN input_fingerprint TEXT")
    if "supersedes" not in rt_cols:
        conn.execute("ALTER TABLE rule_trial ADD COLUMN supersedes TEXT")
    au_cols = {r["name"] for r in conn.execute("PRAGMA table_info(auction)")}
    if "is_inflation_protected" not in au_cols:
        conn.execute("ALTER TABLE auction ADD COLUMN is_inflation_protected INTEGER DEFAULT 0")
    if "is_floating" not in au_cols:
        conn.execute("ALTER TABLE auction ADD COLUMN is_floating INTEGER DEFAULT 0")
    if "auction_group" not in au_cols:
        conn.execute("ALTER TABLE auction ADD COLUMN auction_group TEXT DEFAULT 'Nominal'")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS release_calendar (
             source TEXT, release_name TEXT, period_end TEXT, released_at TEXT, basis TEXT,
             source_url TEXT, PRIMARY KEY (source, release_name, period_end))"""
    )
    series_cols = {r["name"] for r in conn.execute("PRAGMA table_info(series)")}
    if "system_of_record" not in series_cols:
        conn.execute("ALTER TABLE series ADD COLUMN system_of_record INTEGER DEFAULT 0")
    # OPEN-R03: record the series codes resolved by description at first fetch.
    conn.execute(
        """CREATE TABLE IF NOT EXISTS source_code_log (
             source TEXT, series_id TEXT, code TEXT, description TEXT, unit TEXT,
             aliases TEXT, first_seen_at TEXT, PRIMARY KEY (source, series_id, code))"""
    )
    conn.commit()


def seed_release_calendar(conn: sqlite3.Connection, path: Path = CALENDAR_FILE) -> int:
    if not path.exists():
        return 0
    doc = json.loads(path.read_text(encoding="utf-8"))
    rows = doc["rows"] if isinstance(doc, dict) else doc
    for r in rows:
        conn.execute(
            """INSERT OR REPLACE INTO release_calendar
               (source, release_name, period_end, released_at, basis, source_url)
               VALUES (?,?,?,?,?,?)""",
            (r["source"], r["release_name"], r["period_end"], r["released_at"], r["basis"],
             r.get("source_url")),
        )
    conn.commit()
    return len(rows)


def calendar_lookup(conn: sqlite3.Connection) -> dict[tuple[str, str, str], tuple[str, str]]:
    return {(r["source"], r["release_name"], r["period_end"]): (r["released_at"], r["basis"])
            for r in conn.execute("SELECT source, release_name, period_end, released_at, basis FROM release_calendar")}


def _add_months_last_day(period_end: str, months: int) -> str:
    d = date.fromisoformat(period_end)
    total = d.year * 12 + (d.month - 1) + months
    y, m = total // 12, total % 12 + 1
    return f"{y:04d}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}"


def resolve_publication(series_id: str, obs_date: str, freq: str, cfg: dict,
                        cal: dict[tuple[str, str, str], tuple[str, str]]) -> tuple[str, str, str]:
    """Return (published_at, published_basis, period_end) for one observation.

    Calendar dates win. Where only an assumed lag is possible, use a safe date at or after the
    true release. Daily values first seen on the observation day are basis observed.
    """
    pe = period_end_of(obs_date, freq)
    rel = RELEASE_FOR.get(series_id)
    if rel and (rel[0], rel[1], pe) in cal:
        released_at, basis = cal[(rel[0], rel[1], pe)]
        return released_at, basis, pe
    if series_id in BLS_15TH:
        d = date.fromisoformat(pe)
        nxt = d + timedelta(days=1)
        # 15th of the month following the observation month
        total = nxt.year * 12 + (nxt.month - 1)
        y, m = total // 12, total % 12 + 1
        return f"{y:04d}-{m:02d}-15", "assumed", pe
    if series_id in MONTH_END_FOLLOWING:
        return _add_months_last_day(pe, 1), "assumed", pe
    if series_id in BLS_15TH_2M:
        d = date.fromisoformat(pe)
        total = d.year * 12 + (d.month - 1) + 2
        y, m = total // 12, total % 12 + 1
        return f"{y:04d}-{m:02d}-15", "assumed", pe
    if series_id in QUARTER_END_2M:
        return _add_months_last_day(pe, 2), "assumed", pe
    lag = cfg.get("documented_lag_days", 0)
    if freq in ("D", "W", "M") and lag > 0:
        # documented lag in days after the observation date (or period start for monthly)
        return (date.fromisoformat(obs_date) + timedelta(days=lag)).isoformat(), "assumed", pe
    if freq == "D" and lag == 0:
        return obs_date, "observed", pe
    if cfg.get("policy") == "derived":
        return obs_date, "observed", pe
    return obs_date, "assumed", pe


def backup_database(db_path: Path = DB_PATH) -> Path:
    """Consistent copy of the live database before a migration, with bounded retention."""
    out = store.backup_database(db_path, tag="pre_step2")
    store.prune_backups()
    return out


def migrate(conn: sqlite3.Connection, db_path: Path = DB_PATH, do_backup: bool = True) -> dict:
    """Back up, add columns, seed release_calendar, then replace formula rows in one transaction."""
    if do_backup and db_path.exists():
        backup_database(db_path)
    ensure_schema(conn)
    n_cal = seed_release_calendar(conn)
    cal = calendar_lookup(conn)
    reg = series_by_id()
    cols = [r["name"] for r in conn.execute("PRAGMA table_info(observation)")]
    existing = conn.execute(f"SELECT {', '.join(cols)} FROM observation").fetchall()
    new_rows = []
    for r in existing:
        sid = r["series_id"]
        obs = r["obs_date"]
        cfg = reg.get(sid, {})
        freq = cfg.get("freq") or "D"
        row = list(r)
        if "origin" in cols and r["origin"] == "rtdsm":
            # Vintage dates are authoritative. Never replace them with a release-calendar guess.
            row[cols.index("period_end")] = r["period_end"] or period_end_of(obs, freq)
        else:
            pub, basis, pe = resolve_publication(sid, obs, freq, cfg, cal)
            row[cols.index("published_at")] = pub
            row[cols.index("published_basis")] = basis
            row[cols.index("period_end")] = pe
        new_rows.append(tuple(row))
    placeholders = ",".join("?" for _ in cols)
    with conn:
        conn.execute("DELETE FROM observation")
        conn.executemany(
            f"INSERT INTO observation ({', '.join(cols)}) VALUES ({placeholders})", new_rows
        )
    return {"observations": len(new_rows), "calendar_rows": n_cal, "backup": do_backup and db_path.exists()}


def refresh_calendar_from_source(url: str) -> list[dict]:
    """Read the Philadelphia Fed BLS release-date file into calendar rows."""
    import httpx
    import xlrd

    r = httpx.get(url, timeout=40, follow_redirects=True)
    r.raise_for_status()
    sh = xlrd.open_workbook(file_contents=r.content).sheet_by_index(0)
    rows = []
    base = url.split("?")[0]
    for i in range(4, sh.nrows):
        y = sh.cell_value(i, 0)
        if not isinstance(y, (int, float)):
            continue
        y = int(y)
        for m in range(1, 13):
            v = sh.cell_value(i, m)
            if not isinstance(v, (int, float)) or not v:
                continue
            released_at = xlrd.xldate_as_datetime(v, 0).date().isoformat()
            pe = f"{y:04d}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}"
            rows.append({"source": "BLS", "release_name": "Employment Situation",
                         "period_end": pe, "released_at": released_at, "basis": "calendar",
                         "source_url": base})
    return rows
