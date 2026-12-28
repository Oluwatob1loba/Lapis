"""Config, paths, and database access for the Macro Desk."""
from __future__ import annotations

import calendar
import hashlib
import json
import os
import sqlite3
import tomllib
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
DATA = ROOT / "data"
RAW = DATA / "raw"
DB_PATH = DATA / "desk.sqlite"
SITE_DATA = ROOT / "site" / "public" / "data"
TODAY = date.today().isoformat()


def load_dotenv() -> None:
    """Read ROOT/.env (KEY=VALUE lines) into the environment without overwriting existing vars."""
    p = ROOT / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


load_dotenv()


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_series() -> list[dict]:
    with open(CONFIG / "series" / "US.toml", "rb") as f:
        doc = tomllib.load(f)
    return doc["series"]


def series_by_id() -> dict[str, dict]:
    return {s["id"]: s for s in load_series()}


def period_end(obs_date: str, freq: str) -> str:
    """End of the period an observation refers to: the date for D and W, month end for M, quarter end for Q."""
    d = date.fromisoformat(obs_date)
    if freq == "M":
        return f"{d.year}-{d.month:02d}-{calendar.monthrange(d.year, d.month)[1]:02d}"
    if freq == "Q":
        qm = ((d.month - 1) // 3 + 1) * 3
        return f"{d.year}-{qm:02d}-{calendar.monthrange(d.year, qm)[1]:02d}"
    return d.isoformat()


def core_series() -> list[dict]:
    return [s for s in load_series() if s.get("role") == "core"]


def load_glossary() -> dict:
    import yaml

    with open(CONFIG / "glossary.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def connect() -> sqlite3.Connection:
    DATA.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    sql = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    conn.executescript(sql)
    conn.commit()
    from . import migrate
    migrate.ensure_schema(conn)
    migrate.seed_release_calendar(conn)


def register_series(conn: sqlite3.Connection, series: list[dict]) -> None:
    for s in series:
        conn.execute(
            """INSERT INTO series (series_id, title, source, source_series_id, units, freq,
                 seasonal_adj, channel, board_tile, vintage_mode, vintage_source, revision_class,
                 publication_source, redistributable, allow_gaps, notes, role, policy, store, adapter,
                 breaks, system_of_record, license)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(series_id) DO UPDATE SET
                 title=excluded.title, source=excluded.source, source_series_id=excluded.source_series_id,
                 units=excluded.units, freq=excluded.freq, channel=excluded.channel,
                 board_tile=excluded.board_tile, vintage_mode=excluded.vintage_mode,
                 vintage_source=excluded.vintage_source, revision_class=excluded.revision_class,
                 notes=excluded.notes, role=excluded.role, policy=excluded.policy,
                 store=excluded.store, adapter=excluded.adapter, breaks=excluded.breaks,
                 redistributable=excluded.redistributable,
                 system_of_record=excluded.system_of_record, license=excluded.license""",
            (
                s["id"], s["title"], s.get("source"), s.get("source_series_id"), s.get("units"),
                s.get("freq"), s.get("seasonal_adj", "SA"), s.get("channel"), s.get("board_tile"),
                s.get("vintage_mode"), s.get("vintage_source"), s.get("revision_class"),
                s.get("published_at_from", s.get("source")), int(bool(s.get("redistributable", False))),
                0, s.get("note", ""),
                s.get("role", "core"), s.get("policy"), s.get("store"), s.get("adapter"),
                s.get("breaks"), int(bool(s.get("system_of_record", False))),
                s.get("license"),
            ),
        )
    conn.commit()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
