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
        "derived", None, run_id, transform_id="derive_v1", basis="observed",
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


def compute_net_liq(conn, walcl_millions: list[tuple[str, float]], run_id,
                    h41: dict | None = None) -> int:
    """walcl_millions: FRED WALCL in millions of dollars (ephemeral, in memory).
    h41: parsed H.4.1 Wednesday level series (USD million). When present, extend the
    net liquidity history backward from table 5 (total assets, reverse repo: others,
    TGA) before the first daily-computed Wednesday. No rule or hash changes (step 4)."""
    onrrp = latest_series(conn, "US.S4.ON_RRP")
    tga = latest_series(conn, "US.S4.TGA")
    dates = [d for d, _ in walcl_millions]
    rrp = _asof(onrrp, dates)
    tg = _asof(tga, dates)
    rows = []
    for d, w in walcl_millions:
        if d in rrp and d in tg:
            rows.append((d, round(w / 1000.0 - rrp[d] - tg[d], 1)))
    backfill = []
    if h41 and all(k in h41 for k in ("total_assets", "on_rrp", "tga")) and rows:
        assets = dict(h41["total_assets"])
        other_rrp = dict(h41["on_rrp"])
        h41_tga = dict(h41["tga"])
        cutoff = min(d for d, _ in rows)
        for d in sorted(set(assets) & set(other_rrp) & set(h41_tga)):
            if d < cutoff:
                backfill.append((d, round(assets[d] / 1000.0 - other_rrp[d] / 1000.0
                                          - h41_tga[d] / 1000.0, 1)))
    return _write(conn, "US.S4.NET_LIQ", sorted(backfill + rows), run_id)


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


# ---------------------------------------------------------------- rate complex (docs/13)


def _pair(conn, a_id: str, b_id: str, fn) -> list[tuple[str, float]]:
    """Apply fn(a, b) on the dates where both series have a value."""
    a = dict(latest_series(conn, a_id))
    b = dict(latest_series(conn, b_id))
    rows = []
    for d in sorted(set(a) & set(b)):
        try:
            v = fn(a[d], b[d])
        except (ZeroDivisionError, ValueError):
            continue
        if v == v:  # not NaN
            rows.append((d, round(v, 4)))
    return rows


def _forward(short_pct: float, long_pct: float, n_short: float, n_long: float) -> float:
    """Forward rate between two par yields treated as zero-coupon, in percent."""
    growth = ((1.0 + long_pct / 100.0) ** n_long / (1.0 + short_pct / 100.0) ** n_short)
    return (growth ** (1.0 / (n_long - n_short)) - 1.0) * 100.0


def compute_breakeven_pair(conn, nominal_id: str, real_id: str, out_id: str, run_id) -> int:
    rows = _pair(conn, nominal_id, real_id, lambda n, r: n - r)
    return _write(conn, out_id, rows, run_id)


def compute_forward_breakeven(conn, run_id) -> int:
    rows = _pair(conn, "US.S6.BREAKEVEN_5Y", "US.S6.BREAKEVEN_10Y",
                 lambda b5, b10: _forward(b5, b10, 5.0, 10.0))
    return _write(conn, "US.S6.BE_5Y5Y", rows, run_id)


def compute_forwards(conn, run_id) -> int:
    n = 0
    n += _write(conn, "US.S6.FWD_1Y1Y", _pair(conn, "US.S6.UST_1Y", "US.S6.UST_2Y",
                                              lambda y1, y2: _forward(y1, y2, 1.0, 2.0)), run_id)
    n += _write(conn, "US.S6.FWD_2Y1Y", _pair(conn, "US.S6.UST_2Y", "US.S6.UST_3Y",
                                              lambda y2, y3: _forward(y2, y3, 2.0, 3.0)), run_id)
    n += _write(conn, "US.S6.FWD_5Y5Y", _pair(conn, "US.S6.UST_5Y", "US.S6.UST_10Y",
                                              lambda y5, y10: _forward(y5, y10, 5.0, 10.0)), run_id)
    return n


def compute_spreads(conn, run_id) -> int:
    n = 0
    n += _write(conn, "US.S6.SPREAD_2S10S", _pair(conn, "US.S6.UST_2Y", "US.S6.UST_10Y",
                                                  lambda y2, y10: y10 - y2), run_id)
    n += _write(conn, "US.S6.SPREAD_3M10Y", _pair(conn, "US.S6.UST_3M", "US.S6.UST_10Y",
                                                  lambda y3m, y10: y10 - y3m), run_id)
    n += _write(conn, "US.S6.SPREAD_5S30S", _pair(conn, "US.S6.UST_5Y", "US.S6.UST_30Y",
                                                  lambda y5, y30: y30 - y5), run_id)
    # curvature needs three legs on the same date
    y2 = dict(latest_series(conn, "US.S6.UST_2Y"))
    y5 = dict(latest_series(conn, "US.S6.UST_5Y"))
    y10 = dict(latest_series(conn, "US.S6.UST_10Y"))
    curv = [(d, round(2.0 * y5[d] - y2[d] - y10[d], 4)) for d in sorted(set(y2) & set(y5) & set(y10))]
    n += _write(conn, "US.S6.CURV_2S5S10S", curv, run_id)
    return n
