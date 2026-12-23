"""Derived series: breakeven, net liquidity, claims percentile, dollar features."""
from __future__ import annotations

import sqlite3
from bisect import bisect_right

from . import store


def pct_rank(window: list[float], x: float) -> float:
    if not window:
        return float("nan")
    n = sum(1 for v in window if v <= x)
    return 100.0 * n / len(window)


def _clear_derived(conn, series_id):
    conn.execute("DELETE FROM observation WHERE series_id=? AND origin='derived'", (series_id,))


def _write(conn, series_id, rows, run_id):
    """rows: list of (obs_date, value)"""
    _clear_derived(conn, series_id)
    store.put_observations(
        conn, series_id,
        [(d, d, v, "ok", None) for d, v in rows],
        "derived", None, run_id, transform_id="derive_v1",
    )
    conn.commit()
    return len(rows)


def latest_series(conn, series_id: str) -> list[tuple[str, float]]:
    """Latest published value per obs_date for a series (any origin)."""
    q = """SELECT obs_date, value FROM observation o
           WHERE series_id=? AND published_at = (
             SELECT MAX(published_at) FROM observation o2
             WHERE o2.series_id=o.series_id AND o2.obs_date=o.obs_date)
           ORDER BY obs_date"""
    return [(r["obs_date"], r["value"]) for r in conn.execute(q, (series_id,))]


def compute_breakeven(conn, run_id) -> int:
    a = dict(latest_series(conn, "US.S6.UST_10Y"))
    b = dict(latest_series(conn, "US.S6.UST_10Y_REAL"))
    rows = [(d, round(a[d] - b[d], 4)) for d in sorted(set(a) & set(b))]
    return _write(conn, "US.S6.BREAKEVEN_10Y", rows, run_id)


def _asof(series: list[tuple[str, float]], dates: list[str], max_gap_days: int = 7) -> dict[str, float]:
    """For each date, latest value at or before the date within max_gap_days."""
    out = {}
    ds = [d for d, _ in series]
    for d in dates:
        i = bisect_right(ds, d) - 1
        if i >= 0:
            from datetime import date as _date
            gap = (_date.fromisoformat(d) - _date.fromisoformat(ds[i])).days
            if gap <= max_gap_days:
                out[d] = series[i][1]
    return out


def compute_net_liq(conn, walcl_millions: list[tuple[str, float]], run_id) -> int:
    """walcl_millions: FRED WALCL in millions of dollars (ephemeral, in memory)."""
    onrrp = latest_series(conn, "US.S4.ON_RRP")
    tga = latest_series(conn, "US.S4.TGA")
    dates = [d for d, _ in walcl_millions]
    rrp = _asof(onrrp, dates)
    tg = _asof(tga, dates)
    rows = []
    for d, w in walcl_millions:
        if d in rrp and d in tg:
            rows.append((d, round(w / 1000.0 - rrp[d] - tg[d], 1)))
    return _write(conn, "US.S4.NET_LIQ", rows, run_id)


def compute_claims(conn, icsa: list[tuple[str, float]], run_id) -> int:
    """Stored value is the percentile (0-100) of the 4-week average vs its 10-year history."""
    vals = [v for _, v in icsa]
    dates = [d for d, _ in icsa]
    avg4 = []
    for i in range(len(vals)):
        if i >= 3:
            avg4.append(sum(vals[i - 3:i + 1]) / 4.0)
        else:
            avg4.append(None)
    rows = []
    for i in range(len(avg4)):
        if avg4[i] is None or i < 156:  # need at least 3 years of history
            continue
        lo = max(0, i - 520)
        window = [x for x in avg4[lo:i] if x is not None]
        if len(window) < 100:
            continue
        rows.append((dates[i], round(pct_rank(window, avg4[i]), 1)))
    return _write(conn, "US.S2.CLAIMS", rows, run_id)


def compute_dollar(conn, dtw: list[tuple[str, float]], run_id) -> int:
    vals = [v for _, v in dtw]
    dates = [d for d, _ in dtw]
    chg, pct = [], []
    for i in range(len(vals)):
        if i >= 63 and vals[i - 63] != 0:
            chg.append((dates[i], round((vals[i] / vals[i - 63] - 1.0) * 100.0, 3)))
        if i >= 260:
            lo = max(0, i - 2520)
            pct.append((dates[i], round(pct_rank(vals[lo:i], vals[i]), 1)))
    n1 = _write(conn, "US.S5.DOLLAR_BROAD_CHG3M", chg, run_id)
    n2 = _write(conn, "US.S5.DOLLAR_BROAD_PCT", pct, run_id)
    return n1 + n2
