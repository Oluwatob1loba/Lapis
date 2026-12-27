"""Snapshot store and observation writer."""
from __future__ import annotations

import gzip
import hashlib
import json
import sqlite3
from pathlib import Path

from .config import RAW, period_end as period_end_of, series_by_id, utcnow

PARSER_VERSION = "stage1-skeleton-0.1"


def save_snapshot(conn, source, endpoint, url, content: bytes, content_type, http_status, run_id, vintage_date=None):
    sha = hashlib.sha256(content).hexdigest()
    path: Path = RAW / f"{sha}.gz"
    if not path.exists():
        with gzip.open(path, "wb") as f:
            f.write(content)
    sid = f"s_{sha[:16]}"
    conn.execute(
        """INSERT OR IGNORE INTO snapshot (snapshot_id, content_sha256, source, endpoint, url_redacted,
             request_fingerprint, request_params, fetched_at, http_status, attempts, content_type,
             bytes, vintage_date, parser_version)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (sid, sha, source, endpoint, url.split("?")[0], sha[:12], "", utcnow(), http_status, 1,
         content_type, len(content), vintage_date, PARSER_VERSION),
    )
    return sid


def put_observations(conn, series_id, rows, origin, snapshot_id, run_id, transform_id="raw",
                     basis="assumed"):
    """Write observation rows. Each row is (obs_date, published_at, value, status, footnote[, basis]).
    published_basis says how published_at is known: observed, calendar or assumed (P-1)."""
    now = utcnow()
    freq = series_by_id().get(series_id, {}).get("freq") or "D"
    n = 0
    for row in rows:
        obs_date, published_at, value, status, footnote = row[:5]
        if value is None:
            continue
        row_basis = row[5] if len(row) > 5 and row[5] else basis
        pe = period_end_of(obs_date, freq)
        conn.execute(
            """INSERT OR REPLACE INTO observation (series_id, obs_date, published_at, value,
                 value_status, footnote, origin, snapshot_id, run_id, retrieved_at, transform_id,
                 published_basis, period_end)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (series_id, obs_date, published_at, float(value), status or "ok", footnote, origin,
             snapshot_id, run_id, now, transform_id, row_basis, pe),
        )
        n += 1
    return n


def run_start(conn, node_key):
    run_id = f"run_{utcnow().replace('-', '').replace(':', '').replace('T', '_').replace('Z', '')}_{node_key}"
    conn.execute(
        "INSERT OR REPLACE INTO run (run_id, node_key, started_at, status) VALUES (?,?,?,?)",
        (run_id, node_key, utcnow(), "running"),
    )
    conn.commit()
    return run_id


def run_finish(conn, run_id, status, row_count=0, error=None):
    conn.execute(
        "UPDATE run SET status=?, row_count=?, error=?, output_hash=? WHERE run_id=?",
        (status, row_count, error, utcnow(), run_id),
    )
    conn.commit()


def prune_snapshots(conn, endpoint: str, keep_latest: int = 1) -> int:
    """Delete old snapshots for a cumulative source (for example the ACM xls), keeping the newest.
    A snapshot is only removed when no observation references it."""
    rows = conn.execute(
        "SELECT snapshot_id, content_sha256 FROM snapshot WHERE endpoint=? ORDER BY fetched_at DESC, rowid DESC",
        (endpoint,),
    ).fetchall()
    removed = 0
    for r in rows[keep_latest:]:
        sid = r["snapshot_id"]
        refs = conn.execute("SELECT COUNT(*) FROM observation WHERE snapshot_id=?", (sid,)).fetchone()[0]
        if refs:
            continue
        conn.execute("DELETE FROM snapshot WHERE snapshot_id=?", (sid,))
        other = conn.execute("SELECT COUNT(*) FROM snapshot WHERE content_sha256=?", (r["content_sha256"],)).fetchone()[0]
        if other == 0:
            p = RAW / f"{r['content_sha256']}.gz"
            if p.exists():
                p.unlink()
        removed += 1
    conn.commit()
    return removed


def load_observations(conn, series_id, origin=None):
    q = "SELECT obs_date, published_at, value, value_status, origin FROM observation WHERE series_id=?"
    args = [series_id]
    if origin:
        q += " AND origin=?"
        args.append(origin)
    q += " ORDER BY obs_date, published_at"
    out = []
    for r in conn.execute(q, args):
        out.append((r["obs_date"], r["published_at"], r["value"], r["value_status"], r["origin"]))
    return out
