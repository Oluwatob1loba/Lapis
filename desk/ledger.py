"""Release ledger: append-only rows per release, with a benchmark expectation."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import date

from .config import DATA, SITE_DATA, load_series, utcnow
from .rules import RULES


def _period_end(freq: str, obs_date: str) -> str:
    d = date.fromisoformat(obs_date)
    if freq in ("M", "Q"):
        if freq == "M":
            m = d.month
        else:
            m = ((d.month - 1) // 3 + 1) * 3
        nxt = date(d.year + (1 if m == 12 else 0), 1 if m == 12 else m + 1, 1)
        return date.fromordinal(nxt.toordinal() - 1).isoformat()
    return obs_date


def _forecasts(vals: list[float], freq: str) -> dict[str, float]:
    """Four benchmarks for the next value given history vals (oldest first)."""
    last = vals[-1]
    k = min(12, len(vals))
    out = {"naive": last, "mean": sum(vals[-k:]) / k}
    if len(vals) >= 2:
        d = min(12, len(vals) - 1)
        diffs = [vals[-1 - i] - vals[-2 - i] for i in range(d)]
        out["drift"] = last + sum(diffs) / len(diffs)
    else:
        out["drift"] = last
    if freq == "Q":
        out["seasonal_naive"] = vals[-5] if len(vals) >= 5 else last
    else:
        out["seasonal_naive"] = vals[-13] if len(vals) >= 13 else last
    return out


def _best_benchmark(vals: list[float], freq: str) -> tuple[str, float]:
    """Pick the benchmark with the lowest error over the last up to 24 origins."""
    names = ["naive", "mean", "drift", "seasonal_naive"]
    err = {n: [] for n in names}
    start = max(1, len(vals) - 24)
    for i in range(start, len(vals)):
        f = _forecasts(vals[:i], freq)
        for n in names:
            err[n].append(abs(vals[i] - f[n]))
    best = min(names, key=lambda n: sum(err[n]) / len(err[n]) if err[n] else float("inf"))
    f = _forecasts(vals, freq)
    return best, f[best]


def _dimensions() -> dict[str, list[str]]:
    dim = {}
    for r in RULES:
        for sid in r["inputs"]:
            dim.setdefault(sid, [])
            if r["tile"] not in dim[sid]:
                dim[sid].append(r["tile"])
    dim.setdefault("US.S5.DOLLAR_BROAD", ["external"])
    return dim


def build_ledger(conn: sqlite3.Connection) -> list[dict]:
    reg = {s["id"]: s for s in load_series()}
    dim = _dimensions()
    rows: list[dict] = []
    for sid, meta in reg.items():
        if meta.get("role") != "core":
            continue
        freq = meta.get("freq", "D")
        # all vintages, ordered
        obs = list(conn.execute(
            """SELECT obs_date, published_at, value, value_status, footnote, snapshot_id
               FROM observation WHERE series_id=? AND origin='raw'
               ORDER BY obs_date, published_at""", (sid,)))
        if not obs:
            continue
        first: dict[str, tuple] = {}
        vintages: dict[str, list] = {}
        for r in obs:
            d = r["obs_date"]
            vintages.setdefault(d, []).append(r)
            if d not in first or r["published_at"] < first[d]["published_at"]:
                first[d] = r
        dates = sorted(first)
        if freq in ("M", "Q"):
            since = "2018-01-01"
        else:
            since = "2025-01-01"
        vals: list[float] = []
        prev_val = None
        last_release: dict[str, str] = {}
        for d in dates:
            r = first[d]
            v = r["value"]
            vals.append(v)
            release_date = r["published_at"]
            if d >= since:
                changed = prev_val is None or v != prev_val or freq in ("M", "Q")
                if changed:
                    best, exp = _best_benchmark(vals[:-1], freq) if len(vals) > 1 else ("naive", v)
                    rid = hashlib.sha1(f"{sid}|{release_date}|{v}".encode()).hexdigest()[:16]
                    rows.append({
                        "release_id": rid, "series_id": sid, "release_date": release_date,
                        "period_start": d, "period_end": _period_end(freq, d),
                        "first_value": v, "prior_expectation": round(exp, 4),
                        "prior_origin_date": dates[dates.index(d) - 1] if dates.index(d) > 0 else None,
                        "surprise": round(v - exp, 4), "state_dimensions": dim.get(sid, []),
                        "revision_of": None, "source": meta.get("source"),
                        "snapshot_id": r["snapshot_id"],
                        "notes": f"benchmark={best}" + ("; preliminary" if r["value_status"] == "preliminary" else ""),
                    })
                    last_release[d] = rid
            # later vintages that differ from the first value are revisions
            for rv in vintages[d][1:]:
                if rv["value"] == v or d < since:
                    continue
                rid = hashlib.sha1(f"{sid}|{rv['published_at']}|{rv['value']}".encode()).hexdigest()[:16]
                rows.append({
                    "release_id": rid, "series_id": sid, "release_date": rv["published_at"],
                    "period_start": d, "period_end": _period_end(freq, d),
                    "first_value": rv["value"], "prior_expectation": v,
                    "prior_origin_date": release_date, "surprise": round(rv["value"] - v, 4),
                    "state_dimensions": dim.get(sid, []),
                    "revision_of": last_release.get(d), "source": meta.get("source"),
                    "snapshot_id": rv["snapshot_id"], "notes": "revision",
                })
            prev_val = v
    rows.sort(key=lambda x: (x["release_date"], x["series_id"]))
    return rows


def write_ledger(conn: sqlite3.Connection, out_dir=SITE_DATA) -> dict:
    rows = build_ledger(conn)
    titles = {s["id"]: s.get("title") for s in load_series()}
    for r in rows:
        r["series_title"] = titles.get(r["series_id"]) or r["series_id"]
    out_dir.mkdir(parents=True, exist_ok=True)
    local = DATA
    try:
        (local / "release_ledger.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    except OSError:
        pass
    latest = sorted(rows, key=lambda r: r["release_date"], reverse=True)[:400]
    payload = {"generated_at": utcnow(), "rows_total": len(rows), "rows": latest}
    (out_dir / "releases.json").write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return {"rows": len(rows), "exported": len(latest)}
