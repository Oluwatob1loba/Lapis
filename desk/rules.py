"""US state rules v1.0 (docs/12) and the curve classifier."""
from __future__ import annotations

import calendar
import hashlib
import json
import math
import sqlite3
import statistics
from datetime import date, timedelta

from .config import canonical, period_end, series_by_id, utcnow
from .derive import pct_rank

RULE_VERSION = "1.0"

# Per-series staleness (D-048, proposal P-2; return 01 section 2). A series is stale when its next
# release should already have arrived: age from the period end against the publication lag, plus the
# release interval, plus a grace allowance. Replaces the old fixed LAGS by observation frequency.
GRACE_DAYS = {"D": 4, "W": 2, "M": 7, "Q": 10}
LAG_SAMPLE = {"D": (26, 12), "W": (26, 12), "M": (24, 6), "Q": (12, 4)}  # last N releases, minimum
LAG_BASIS_ALLOWED = ("observed", "calendar")  # assumed dates never estimate a lag
# documented lag, release interval, grace: fallback when the registry row is missing
FREQ_STALE_DEFAULTS = {"D": (0, 1, 4), "W": (5, 7, 2), "M": (14, 31, 7), "Q": (30, 92, 10)}


def release_history(rows, freq: str, basis: str = "assumed") -> list[dict]:
    """First release per period from stored observations [(obs_date, published_at, value[, basis])].
    Only rows with basis observed or calendar estimate a lag; assumed dates never count.
    A row's own basis overrides the default basis argument when present."""
    first: dict[str, tuple[str, str]] = {}
    for r in rows:
        d, p = r[0], r[1]
        b = r[3] if len(r) > 3 and r[3] is not None else basis
        if b not in LAG_BASIS_ALLOWED:
            continue
        pe = period_end(d, freq)
        if pe not in first or p < first[pe][0]:
            first[pe] = (p, b)
    return [{"period_end": pe, "published_at": p, "basis": b}
            for pe, (p, b) in sorted(first.items())]


def observed_lag(releases, freq: str, as_of: str | None = None):
    """90th percentile, rounded up, of published_at minus period_end over the last N releases with
    basis observed or calendar. Returns (lag_days, n_used), or (None, n) below the minimum sample."""
    n_max, n_min = LAG_SAMPLE.get(freq, (24, 6))
    lags = []
    for r in releases:
        if r.get("basis") not in LAG_BASIS_ALLOWED:
            continue
        if as_of is not None and r["published_at"] > as_of:
            continue
        lags.append((date.fromisoformat(r["published_at"]) - date.fromisoformat(r["period_end"])).days)
    lags = lags[-n_max:]
    if len(lags) < n_min:
        return None, len(lags)
    lags.sort()
    pos = 0.9 * (len(lags) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(lags) - 1)
    value = lags[lo] + (lags[hi] - lags[lo]) * (pos - lo)
    return math.ceil(value), len(lags)


def staleness_row(series_id: str, last_obs_date: str, as_of: str, freq: str, cfg: dict | None = None,
                  releases=()) -> dict:
    """One ragged-edge input row: age from the period end, lag, interval, grace, stale."""
    cfg = cfg or {}
    lag_doc, interval, grace = FREQ_STALE_DEFAULTS.get(freq, (0, 1, 4))
    lag_doc = cfg.get("documented_lag_days", lag_doc)
    interval = cfg.get("release_interval_days", interval)
    grace = cfg.get("grace_days", grace)
    pe = period_end(last_obs_date, freq)
    age = (date.fromisoformat(as_of) - date.fromisoformat(pe)).days
    lag_obs, n = observed_lag(releases, freq, as_of)
    if lag_obs is None:
        lag_days, lag_basis = lag_doc, "documented"
    else:
        lag_days, lag_basis = lag_obs, "observed"
    stale_after = lag_days + interval + grace
    next_release = (date.fromisoformat(pe) + timedelta(days=interval + lag_days)).isoformat()
    return {"series_id": series_id, "last_obs_date": last_obs_date, "period_end": pe, "age_days": age,
            "lag_days": lag_days, "lag_basis": lag_basis, "lag_n": n,
            "release_interval_days": interval, "grace_days": grace, "stale_after_days": stale_after,
            "next_release_expected": next_release, "stale": age > stale_after, "stale_reason": None}


def series_staleness(book: "Book", series_id: str, last_obs_date: str, as_of: str, reg: dict,
                     cache: dict | None = None, _seen=None) -> dict:
    """Staleness for one input. A derived series is stale when any parent is stale and shows the
    oldest parent. When a declared parent is not stored (ephemeral) or none is declared, the series
    is aged from its own last observation with its own registry cadence."""
    cache = {} if cache is None else cache
    cfg = reg.get(series_id, {})
    freq = cfg.get("freq") or "D"
    if series_id not in cache:
        cache[series_id] = release_history(book.rows.get(series_id, []), freq)
    own = staleness_row(series_id, last_obs_date, as_of, freq, cfg, cache[series_id])
    own["freq"] = freq
    bases = [r[3] for r in book.rows.get(series_id, []) if r[0] == last_obs_date and len(r) > 3 and r[3]]
    if bases:
        own["published_basis"] = bases[-1]
    parents = cfg.get("parents") or []
    seen = set(_seen or ())
    if not parents or series_id in seen:
        return own
    seen.add(series_id)
    rows = []
    for pid in parents:
        pobs = book.upto(pid, as_of)
        if not pobs:
            return own  # a parent is not stored (ephemeral): age the series itself
        rows.append(series_staleness(book, pid, pobs[-1][0], as_of, reg, cache, seen))
    oldest = max(rows, key=lambda r: r["age_days"] if r["age_days"] is not None else -1)
    late = [r for r in rows if r["stale"]]
    out = dict(oldest)
    out.update({"series_id": series_id, "last_obs_date": last_obs_date, "freq": freq,
                "oldest_parent": oldest["series_id"], "stale": bool(late),
                "stale_reason": f"parent stale: {late[0]['series_id']}" if late else None})
    if "published_basis" in own:
        out["published_basis"] = own["published_basis"]
    return out

# ---------------------------------------------------------------- data access


class Book:
    """All observations by series: list of (obs_date, published_at, value[, published_basis])."""

    def __init__(self, conn: sqlite3.Connection):
        self.rows: dict[str, list[tuple]] = {}
        cols = {r["name"] for r in conn.execute("PRAGMA table_info(observation)")}
        sel = "SELECT series_id, obs_date, published_at, value"
        if "published_basis" in cols:
            sel += ", published_basis"
        for r in conn.execute(sel + " FROM observation ORDER BY series_id, obs_date, published_at"):
            row = (r["obs_date"], r["published_at"], r["value"])
            if "published_basis" in cols:
                row += (r["published_basis"],)
            self.rows.setdefault(r["series_id"], []).append(row)

    def upto(self, series_id: str, as_of: str) -> list[tuple[str, float]]:
        out: dict[str, float] = {}
        for r in self.rows.get(series_id, []):
            d, p, v = r[0], r[1], r[2]
            if d <= as_of and p <= as_of:
                out[d] = v  # later published_at wins (sorted)
        return sorted(out.items())

    def latest_pub(self, series_id: str, as_of: str) -> str | None:
        best = None
        for r in self.rows.get(series_id, []):
            d, p = r[0], r[1]
            if d <= as_of and p <= as_of and (best is None or p > best):
                best = p
        return best


def last(obs):
    return obs[-1][1] if obs else None


def ago(obs, n):
    return obs[-1 - n][1] if len(obs) > n else None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def score_ge(x, hi, lo):
    if x is None:
        return None
    if x >= hi:
        return 1
    if x < lo:
        return -1
    return 0


# ---------------------------------------------------------------- tile rules


def _input(series_id, obs, value, feature, score):
    return {"series_id": series_id, "obs_date": obs[-1][0] if obs else None, "value": value,
            "feature": feature, "score": score}


def t1_growth(book: Book, as_of: str) -> dict:
    inputs, missing = [], []
    gdp = book.upto("US.S1.GDP_REAL", as_of)
    if len(gdp) >= 2:
        f = mean([gdp[-1][1], gdp[-2][1]])
        s = score_ge(f, 2.0, 1.0)
        inputs.append(_input("US.S1.GDP_REAL", gdp, gdp[-1][1], {"two_quarter_avg_saar": round(f, 3)}, s))
    else:
        missing.append("US.S1.GDP_REAL")
    pay = book.upto("US.S1.PAYROLLS", as_of)
    if len(pay) >= 4:
        diffs = [pay[i][1] - pay[i - 1][1] for i in range(len(pay) - 3, len(pay))]
        f = mean(diffs)
        s = score_ge(f, 100.0, 50.0)
        inputs.append(_input("US.S1.PAYROLLS", pay, pay[-1][1], {"three_month_avg_change_k": round(f, 1)}, s))
    else:
        missing.append("US.S1.PAYROLLS")
    un = book.upto("US.S1.UNRATE", as_of)
    sahm = None
    if len(un) >= 16:
        chg = un[-1][1] - un[-4][1]
        s = None
        if chg <= 0.0:
            s = 1
        elif chg >= 0.3:
            s = -1
        else:
            s = 0
        ma = [mean([un[i - 2][1], un[i - 1][1], un[i][1]]) for i in range(2, len(un))]
        sahm = ma[-1] - min(ma[-13:-1])
        inputs.append(_input("US.S1.UNRATE", un, un[-1][1], {"three_month_change_pp": round(chg, 2), "sahm": round(sahm, 2)}, s))
    else:
        missing.append("US.S1.UNRATE")
    cl = book.upto("US.S2.CLAIMS", as_of)
    if cl:
        p = cl[-1][1]
        s = 1 if p <= 40 else (-1 if p >= 80 else 0)
        inputs.append(_input("US.S2.CLAIMS", cl, round(p, 1), {"percentile_4wk_avg": round(p, 1)}, s))
    else:
        missing.append("US.S2.CLAIMS")

    present = len(inputs)
    total = 4
    if present < total / 2:
        label, total_score, breadth = "insufficient", None, f"{present} of {total} present"
    else:
        total_score = sum(i["score"] for i in inputs)
        if sahm is not None and sahm >= 0.5:
            label = "Contracting"
        elif total_score >= 2:
            label = "Expanding"
        elif total_score <= -2:
            label = "Contracting"
        else:
            label = "Neutral"
        n_up = sum(1 for i in inputs if i["score"] == 1)
        n_dn = sum(1 for i in inputs if i["score"] == -1)
        breadth = f"{max(n_up, n_dn)} of {total} " + ("expanding" if n_up >= n_dn else "contracting")
    return {"label": label, "sublabel": None, "inputs": inputs, "missing": missing,
            "features": {"score_sum": total_score, "sahm": None if sahm is None else round(sahm, 3)},
            "breadth": breadth, "veto": bool(sahm is not None and sahm >= 0.5)}


def _month_before(ym: str, n: int) -> str:
    """Calendar month n months before ym (YYYY-MM)."""
    total = int(ym[:4]) * 12 + int(ym[5:7]) - 1 - n
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def t2_inflation(book: Book, as_of: str) -> dict:
    """Calendar-month lookup, not list position (return 01 section 1.2). A missing comparison
    month is a missing feature with a written reason; never interpolated (U5)."""
    inputs, missing, hot, cool = [], [], 0, 0
    missing_reasons: dict[str, str] = {}
    gap_months: dict[str, str] = {}
    for sid, name in (("US.S3.CPI_CORE", "core CPI"), ("US.S3.PCE_CORE", "core PCE")):
        obs = book.upto(sid, as_of)
        if len(obs) >= 13:
            by_month = {d[:7]: v for d, v in obs}
            base = obs[-1][0][:7]
            m3, m12 = _month_before(base, 3), _month_before(base, 12)
            v0, v3, v12 = by_month.get(base), by_month.get(m3), by_month.get(m12)
            if v0 is None or v3 is None:
                missing.append(sid)
                missing_reasons[sid] = "base month not published (lapse in appropriations)"
                gap_months[sid] = m3 if v3 is None else base
                continue
            ann3 = ((v0 / v3) ** 4 - 1.0) * 100.0
            yoy = None if v12 is None else (v0 / v12 - 1.0) * 100.0
            if v12 is None:
                missing_reasons[sid] = "base month not published (lapse in appropriations)"
                gap_months[sid] = m12
            h = ann3 >= 2.5
            c = ann3 <= 2.0
            hot += int(h)
            cool += int(c)
            inputs.append(_input(sid, obs, round(v0, 3),
                                 {"ann3m": round(ann3, 2), "yoy": None if yoy is None else round(yoy, 2),
                                  "base_month": base, "m3_month": m3, "m12_month": m12,
                                  "hot": h, "cool": c}, None))
        else:
            missing.append(sid)
    be = book.upto("US.S6.BREAKEVEN_10Y", as_of)
    if len(be) >= 70:
        chg = be[-1][1] - be[-64][1]
        window = [v for _, v in be[max(0, len(be) - 2521):-1]]
        pct = pct_rank(window, be[-1][1])
        h = (chg >= 0.20) or (pct >= 80)
        c = pct <= 40
        hot += int(h)
        cool += int(c)
        inputs.append(_input("US.S6.BREAKEVEN_10Y", be, round(be[-1][1], 3),
                             {"chg3m_pp": round(chg, 3), "percentile": round(pct, 1), "hot": h, "cool": c}, None))
    else:
        missing.append("US.S6.BREAKEVEN_10Y")
    present = len(inputs)
    if present < 1.5:
        label, breadth = "insufficient", f"{present} of 3 present"
    else:
        if hot >= 2:
            label = "Rising"
        elif cool >= 2:
            label = "Easing"
        else:
            label = "Sticky"
        breadth = f"{max(hot, cool)} of 3 " + ("hot" if hot >= cool else "cool")
    return {"label": label, "sublabel": None, "inputs": inputs, "missing": missing,
            "missing_reasons": missing_reasons, "gap_months": gap_months,
            "features": {"hot": hot, "cool": cool}, "breadth": breadth, "veto": False}


def t3_policy(book: Book, as_of: str) -> dict:
    inputs, missing = [], []
    ctx = {}
    effr = book.upto("US.S4.EFFR", as_of)
    if len(effr) >= 64:
        chg_bp = (effr[-1][1] - effr[-64][1]) * 100.0
        label = "Tightening" if chg_bp >= 25 else ("Easing" if chg_bp <= -25 else "On hold")
        inputs.append(_input("US.S4.EFFR", effr, round(effr[-1][1], 3), {"chg3m_bp": round(chg_bp, 1)}, None))
    else:
        label = "insufficient"
        missing.append("US.S4.EFFR")
    nl = book.upto("US.S4.NET_LIQ", as_of)
    sub = "insufficient"
    if len(nl) >= 80:
        chg13 = [nl[i][1] - nl[i - 13][1] for i in range(13, len(nl))]
        start = max(0, len(chg13) - 521)
        window = chg13[start:-1]
        pct = pct_rank(window, chg13[-1])
        sub = "Ample" if pct >= 60 else ("Tight" if pct <= 30 else "Neutral")
        # window length of the percentile history, shown beside the sub-label (return 01 section 1.3)
        try:
            ctx["net_liquidity_window_start"] = nl[start][0]
            ctx["net_liquidity_window_years"] = round(
                (date.fromisoformat(as_of) - date.fromisoformat(nl[start][0])).days / 365.25, 1)
        except ValueError:
            pass  # synthetic test dates: the window length is display only
        inputs.append(_input("US.S4.NET_LIQ", nl, round(nl[-1][1], 1),
                             {"chg13w_bn": round(chg13[-1], 1), "percentile": round(pct, 1)}, None))
    else:
        missing.append("US.S4.NET_LIQ")
    pce = book.upto("US.S3.PCE_CORE", as_of)
    if effr and len(pce) >= 13:
        ctx["real_policy_gap_pp"] = round(effr[-1][1] - (pce[-1][1] / pce[-13][1] - 1.0) * 100.0, 2)
    y2 = book.upto("US.S6.UST_2Y", as_of)
    if effr and y2:
        ctx["priced_path_2y_minus_effr_bp"] = round((y2[-1][1] - effr[-1][1]) * 100.0, 1)
    return {"label": label, "sublabel": sub, "inputs": inputs, "missing": missing,
            "features": ctx, "breadth": f"{len(inputs)} of 2 present", "veto": False}


def t4_external(book: Book, as_of: str) -> dict:
    inputs, missing = [], []
    chg = book.upto("US.S5.DOLLAR_BROAD_CHG3M", as_of)
    pct = book.upto("US.S5.DOLLAR_BROAD_PCT", as_of)
    label, sub = "insufficient", "insufficient"
    if chg:
        c = chg[-1][1]
        label = "Strengthening" if c >= 1.5 else ("Weakening" if c <= -1.5 else "Steady")
        inputs.append(_input("US.S5.DOLLAR_BROAD_CHG3M", chg, round(c, 2), {"chg3m_pct": round(c, 2)}, None))
    else:
        missing.append("US.S5.DOLLAR_BROAD_CHG3M")
    if pct:
        p = pct[-1][1]
        sub = "High" if p >= 80 else ("Low" if p <= 20 else "Mid")
        inputs.append(_input("US.S5.DOLLAR_BROAD_PCT", pct, round(p, 1), {"percentile": round(p, 1)}, None))
    return {"label": label, "sublabel": sub, "inputs": inputs, "missing": missing,
            "features": {}, "breadth": f"{len(inputs)} of 2 present", "veto": False}


PAIRS = [("3m2s", "US.S6.UST_3M", "US.S6.UST_2Y"), ("3m5s", "US.S6.UST_3M", "US.S6.UST_5Y"),
         ("3m10s", "US.S6.UST_3M", "US.S6.UST_10Y"), ("3m30s", "US.S6.UST_3M", "US.S6.UST_30Y"),
         ("2s5s", "US.S6.UST_2Y", "US.S6.UST_5Y"), ("2s10s", "US.S6.UST_2Y", "US.S6.UST_10Y"),
         ("2s30s", "US.S6.UST_2Y", "US.S6.UST_30Y"), ("5s10s", "US.S6.UST_5Y", "US.S6.UST_10Y"),
         ("5s30s", "US.S6.UST_5Y", "US.S6.UST_30Y"), ("10s30s", "US.S6.UST_10Y", "US.S6.UST_30Y")]


def curve_regimes(book: Book, as_of: str) -> list[dict]:
    out = []
    for name, s_id, l_id in PAIRS:
        s = book.upto(s_id, as_of)
        l = book.upto(l_id, as_of)
        if len(s) < 64 or len(l) < 64:
            out.append({"pair": name, "label": "insufficient", "spread_chg_bp": None})
            continue
        ds = (s[-1][1] - s[-64][1]) * 100.0
        dl = (l[-1][1] - l[-64][1]) * 100.0
        mean_chg = (ds + dl) / 2.0
        spread_chg = dl - ds
        direction = "bear" if mean_chg >= 10 else ("bull" if mean_chg <= -10 else "unchanged")
        spread = "steepener" if spread_chg >= 10 else ("flattener" if spread_chg <= -10 else "flat")
        if spread == "flat":
            label = f"{name} little changed"
        elif direction == "unchanged":
            label = f"{name} {'steeper' if spread == 'steepener' else 'flatter'}, direction mixed"
        else:
            label = f"{name} {direction} {spread}"
        out.append({"pair": name, "label": label, "direction": direction, "spread": spread,
                    "spread_chg_bp": round(spread_chg, 1), "mean_leg_chg_bp": round(mean_chg, 1),
                    "short": s_id.split(".")[-1].replace("UST_", "").lower(),
                    "long": l_id.split(".")[-1].replace("UST_", "").lower()})
    return out


def t5_market(book: Book, as_of: str) -> dict:
    inputs, missing, ctx = [], [], {}
    y10 = book.upto("US.S6.UST_10Y", as_of)
    label, driver = "insufficient", None
    if len(y10) >= 64:
        chg_bp = (y10[-1][1] - y10[-64][1]) * 100.0
        label = "Rising" if chg_bp >= 15 else ("Falling" if chg_bp <= -15 else "Range-bound")
        inputs.append(_input("US.S6.UST_10Y", y10, round(y10[-1][1], 3), {"chg63_bp": round(chg_bp, 1)}, None))
        ctx["chg63_bp"] = round(chg_bp, 1)
    else:
        missing.append("US.S6.UST_10Y")
    real = book.upto("US.S6.UST_10Y_REAL", as_of)
    be = book.upto("US.S6.BREAKEVEN_10Y", as_of)
    if len(real) >= 64 and len(be) >= 64 and label in ("Rising", "Falling"):
        dr = (real[-1][1] - real[-64][1]) * 100.0
        db = (be[-1][1] - be[-64][1]) * 100.0
        driver = "real-led" if abs(dr) >= abs(db) else "breakeven-led"
        ctx["real_chg63_bp"] = round(dr, 1)
        ctx["breakeven_chg63_bp"] = round(db, 1)
        inputs.append(_input("US.S6.UST_10Y_REAL", real, round(real[-1][1], 3), {"chg63_bp": round(dr, 1)}, None))
        inputs.append(_input("US.S6.BREAKEVEN_10Y", be, round(be[-1][1], 3), {"chg63_bp": round(db, 1)}, None))
    effr = book.upto("US.S4.EFFR", as_of)
    y2 = book.upto("US.S6.UST_2Y", as_of)
    if effr and y2:
        ctx["priced_path_2y_minus_effr_bp"] = round((y2[-1][1] - effr[-1][1]) * 100.0, 1)
    if effr and y10:
        ctx["slope_10y_minus_effr_bp"] = round((y10[-1][1] - effr[-1][1]) * 100.0, 1)
    if real:
        window = [v for _, v in real[max(0, len(real) - 2521):-1]]
        ctx["real_10y_percentile"] = round(pct_rank(window, real[-1][1]), 1)
    tp = book.upto("US.S6.TERM_PREM_10Y", as_of)
    if len(tp) >= 64:
        ctx["term_premium_chg63_bp"] = round((tp[-1][1] - tp[-64][1]) * 100.0, 1)
        inputs.append(_input("US.S6.TERM_PREM_10Y", tp, round(tp[-1][1], 3), {}, None))
    else:
        missing.append("US.S6.TERM_PREM_10Y")
    regimes = curve_regimes(book, as_of)
    ctx["curve_regimes"] = regimes
    return {"label": label, "sublabel": driver, "inputs": inputs, "missing": missing,
            "features": ctx, "breadth": f"{len(inputs)} of {len(inputs) + len(missing)} present", "veto": False}


RULES = [
    {"id": "US.T1.GROWTH_SLACK", "tile": "growth_slack", "title": "Growth and slack", "fn": t1_growth,
     "inputs": ["US.S1.GDP_REAL", "US.S1.PAYROLLS", "US.S1.UNRATE", "US.S2.CLAIMS"],
     "text": "Expanding when at least two of four gauges are strong (GDP 2q average at least 2.0 percent, payrolls 3-month average at least 100k, unemployment 3-month change at most 0.0 pp, claims 4-week average percentile at most 40). Contracting when at least two are weak (GDP below 1.0, payrolls below 50k, unemployment at least +0.3 pp, claims at least 80th) or when the Sahm rule is at least 0.50 pp. Otherwise Neutral."},
    {"id": "US.T2.INFLATION", "tile": "inflation", "title": "Inflation", "fn": t2_inflation,
     "inputs": ["US.S3.CPI_CORE", "US.S3.PCE_CORE", "US.S6.BREAKEVEN_10Y"],
     "text": "Rising when at least two of three gauges are hot: core CPI or core PCE 3-month annualized at least 2.5 percent; 10y breakeven up at least 0.20 pp in 3 months or at the 80th percentile. Easing when at least two are cool: cores at or below 2.0 percent; breakeven at or below the 40th percentile. Otherwise Sticky."},
    {"id": "US.T3.POLICY_LIQUIDITY", "tile": "policy_liquidity", "title": "Policy and liquidity", "fn": t3_policy,
     "inputs": ["US.S4.EFFR", "US.S4.NET_LIQ"],
     "text": "Policy: Tightening when EFFR 3-month change is at least +25 bp, Easing at most -25 bp, else On hold. Liquidity: Ample when the 13-week change in net liquidity is at the 60th percentile or above, Tight at the 30th or below, else Neutral."},
    {"id": "US.T4.EXTERNAL", "tile": "external", "title": "External", "fn": t4_external,
     "inputs": ["US.S5.DOLLAR_BROAD_CHG3M", "US.S5.DOLLAR_BROAD_PCT"],
     "text": "Strengthening when the broad dollar is up at least 1.5 percent over 3 months, Weakening at most -1.5 percent, else Steady. Position: High at the 80th percentile or above, Low at the 20th or below, else Mid."},
    {"id": "US.T5.MARKET_PRICING", "tile": "market_pricing", "title": "Market pricing", "fn": t5_market,
     "inputs": ["US.S6.UST_10Y", "US.S6.UST_10Y_REAL", "US.S6.BREAKEVEN_10Y", "US.S6.TERM_PREM_10Y"],
     "text": "Rising when the 10y nominal is up at least 15 bp over 63 trading days, Falling at most -15 bp, else Range-bound. Driver: real-led or breakeven-led by the larger absolute change. Curve panel labels all ten pairs on two axes with 10 bp cutoffs."},
]


# ---------------------------------------------------------------- object rules (docs/13)


def _pct_window(obs, n=2520):
    """Percentile of the latest value against its trailing n observations, excluding itself."""
    if len(obs) < 260:
        return None
    window = [v for _, v in obs[max(0, len(obs) - n - 1):-1]]
    return round(pct_rank(window, obs[-1][1]), 1) if window else None


def _bucket(p):
    if p is None:
        return None
    return "High" if p >= 80 else ("Low" if p <= 20 else "Mid")


def r1_rates(book: Book, as_of: str) -> dict:
    """US rate complex, docs/13. Vector first, headline earned (Low/Mid/High on the 10y percentile)."""
    inputs, missing = [], []

    def take(sid, min_n=1):
        o = book.upto(sid, as_of)
        if len(o) < min_n:
            missing.append(sid)
            return None
        return o

    y10 = take("US.S6.UST_10Y", 64)
    real = take("US.S6.UST_10Y_REAL", 64)
    be = take("US.S6.BREAKEVEN_10Y", 64)
    tp = take("US.S6.TERM_PREM_10Y", 64)
    rn10 = take("US.S6.RN_10Y", 1)
    s2s10s = take("US.S6.SPREAD_2S10S", 64)
    s3m10y = take("US.S6.SPREAD_3M10Y", 64)
    s5s30s = take("US.S6.SPREAD_5S30S", 64)
    curv = take("US.S6.CURV_2S5S10S", 1)
    y2 = take("US.S6.UST_2Y", 64)
    y3m = take("US.S6.UST_3M", 1)
    y5 = take("US.S6.UST_5Y", 1)
    y30 = take("US.S6.UST_30Y", 1)
    effr = take("US.S4.EFFR", 64)
    f1y1y = take("US.S6.FWD_1Y1Y", 1)
    f2y1y = take("US.S6.FWD_2Y1Y", 1)
    f5y5y = take("US.S6.FWD_5Y5Y", 1)
    be5y5y = take("US.S6.BE_5Y5Y", 64)

    if not (y10 and real and be):
        return {"label": "insufficient", "sublabel": None, "inputs": [], "missing": missing,
                "features": {}, "breadth": "insufficient", "veto": False}

    p10 = _pct_window(y10)
    p_real = _pct_window(real)
    p_be = _pct_window(be)
    p_tp = _pct_window(tp) if tp else None
    label = _bucket(p10) or "Mid"

    chg63 = (y10[-1][1] - y10[-64][1]) * 100.0
    real_chg63 = (real[-1][1] - real[-64][1]) * 100.0
    be_chg63 = (be[-1][1] - be[-64][1]) * 100.0
    momentum = "Rising" if chg63 >= 15 else ("Falling" if chg63 <= -15 else "Range-bound")
    driver = None
    if momentum in ("Rising", "Falling"):
        driver = "real-led" if abs(real_chg63) >= abs(be_chg63) else "breakeven-led"
    tp_chg63 = (tp[-1][1] - tp[-64][1]) * 100.0 if tp else None

    two_minus_effr = (y2[-1][1] - effr[-1][1]) * 100.0 if (y2 and effr) else None
    path_label = None
    if two_minus_effr is not None:
        path_label = "Cuts" if two_minus_effr <= -25 else ("Hikes" if two_minus_effr >= 25 else "On hold")

    s2_bp = s2s10s[-1][1] * 100.0
    s2_chg63 = (s2s10s[-1][1] - s2s10s[-64][1]) * 100.0
    curve_label = "Inverted" if s2_bp < 0 else ("Flat" if s2_bp < 50 else "Steep")
    curve_mom = "Steepening" if s2_chg63 >= 10 else ("Flattening" if s2_chg63 <= -10 else "Stable")

    # read-change flags, pre-registered in docs/13 section 4
    flags = []
    if len(y10) >= 22:
        v = (y10[-1][1] - y10[-22][1]) * 100.0
        flags.append({"id": "F1", "text": "10y moves at least 25 bp in 21 trading days",
                      "active": abs(v) >= 25.0, "value": round(v, 1), "unit": "bp"})
    flags.append({"id": "F2", "text": "2s10s moves at least 15 bp in 63 trading days",
                  "active": abs(s2_chg63) >= 15.0, "value": round(s2_chg63, 1), "unit": "bp"})
    if tp_chg63 is not None:
        flags.append({"id": "F3", "text": "term premium moves at least 20 bp in 63 days while the real yield moves less than 10 bp",
                      "active": abs(tp_chg63) >= 20.0 and abs(real_chg63) < 10.0,
                      "value": round(tp_chg63, 1), "unit": "bp"})
    flags.append({"id": "F4", "text": "10y real yield moves at least 25 bp in 63 trading days",
                  "active": abs(real_chg63) >= 25.0, "value": round(real_chg63, 1), "unit": "bp"})
    if be5y5y:
        v = (be5y5y[-1][1] - be5y5y[-64][1]) * 100.0
        flags.append({"id": "F5", "text": "5y5y forward breakeven moves at least 15 bp in 63 trading days",
                      "active": abs(v) >= 15.0, "value": round(v, 1), "unit": "bp"})
    if y2 and effr:
        v = ((y2[-1][1] - effr[-1][1]) - (y2[-64][1] - effr[-64][1])) * 100.0
        flags.append({"id": "F6", "text": "2y minus EFFR moves at least 25 bp in 63 trading days",
                      "active": abs(v) >= 25.0, "value": round(v, 1), "unit": "bp"})

    dims = {
        "level": {"value": round(y10[-1][1], 3), "percentile": p10, "label": _bucket(p10)},
        "real": {"value": round(real[-1][1], 3), "percentile": p_real, "label": _bucket(p_real)},
        "breakeven": {"value": round(be[-1][1], 3), "percentile": p_be, "label": _bucket(p_be)},
        "term_premium": {"value": round(tp[-1][1], 3) if tp else None, "percentile": p_tp,
                         "label": _bucket(p_tp)},
        "curve": {"spread_2s10s_bp": round(s2_bp, 1),
                  "spread_3m10y_bp": round(s3m10y[-1][1] * 100.0, 1),
                  "spread_5s30s_bp": round(s5s30s[-1][1] * 100.0, 1),
                  "curvature_2s5s10s_bp": round(curv[-1][1] * 100.0, 1),
                  "label": curve_label},
        "priced_path": {"two_year_minus_effr_bp": None if two_minus_effr is None else round(two_minus_effr, 1),
                        "fwd_1y1y": round(f1y1y[-1][1], 3) if f1y1y else None,
                        "fwd_2y1y": round(f2y1y[-1][1], 3) if f2y1y else None,
                        "fwd_5y5y": round(f5y5y[-1][1], 3) if f5y5y else None,
                        "label": path_label},
        "momentum": {"chg63_bp": round(chg63, 1), "real_chg63_bp": round(real_chg63, 1),
                     "breakeven_chg63_bp": round(be_chg63, 1),
                     "term_premium_chg63_bp": None if tp_chg63 is None else round(tp_chg63, 1),
                     "label": momentum, "driver": driver},
        "curve_momentum": {"spread_2s10s_chg63_bp": round(s2_chg63, 1), "label": curve_mom},
    }
    identities = {
        "nominal_minus_real_minus_breakeven_pp": round(y10[-1][1] - real[-1][1] - be[-1][1], 4),
        "nominal_minus_rn_minus_tp_pp": (round(y10[-1][1] - rn10[-1][1] - tp[-1][1], 4)
                                         if (rn10 and tp) else None),
    }
    features = {
        "dimensions": dims,
        "flags": flags,
        "identities": identities,
        "ust10y_level": round(y10[-1][1], 3),
        "ust10y_percentile": p10,
        "ust10y_chg63_bp": round(chg63, 1),
        "real_10y_percentile": p_real,
        "breakeven_10y_percentile": p_be,
        "term_premium_10y_percentile": p_tp,
        "spread_2s10s_bp": round(s2_bp, 1),
        "spread_2s10s_chg63_bp": round(s2_chg63, 1),
        "two_minus_effr_bp": None if two_minus_effr is None else round(two_minus_effr, 1),
        "be_5y5y": round(be5y5y[-1][1], 3) if be5y5y else None,
    }

    def add(sid, obs, value, feat):
        inputs.append(_input(sid, obs, value, feat, None))

    add("US.S6.UST_10Y", y10, round(y10[-1][1], 3), {"chg63_bp": round(chg63, 1), "percentile": p10})
    add("US.S6.UST_10Y_REAL", real, round(real[-1][1], 3), {"chg63_bp": round(real_chg63, 1), "percentile": p_real})
    add("US.S6.BREAKEVEN_10Y", be, round(be[-1][1], 3), {"chg63_bp": round(be_chg63, 1), "percentile": p_be})
    if tp:
        add("US.S6.TERM_PREM_10Y", tp, round(tp[-1][1], 3),
            {"chg63_bp": None if tp_chg63 is None else round(tp_chg63, 1), "percentile": p_tp})
    if rn10:
        add("US.S6.RN_10Y", rn10, round(rn10[-1][1], 3), {})
    add("US.S6.SPREAD_2S10S", s2s10s, round(s2s10s[-1][1], 4), {"bp": round(s2_bp, 1), "chg63_bp": round(s2_chg63, 1)})
    add("US.S6.SPREAD_3M10Y", s3m10y, round(s3m10y[-1][1], 4), {"bp": round(s3m10y[-1][1] * 100.0, 1)})
    add("US.S6.SPREAD_5S30S", s5s30s, round(s5s30s[-1][1], 4), {"bp": round(s5s30s[-1][1] * 100.0, 1)})
    add("US.S6.CURV_2S5S10S", curv, round(curv[-1][1], 4), {"bp": round(curv[-1][1] * 100.0, 1)})
    if y2:
        add("US.S6.UST_2Y", y2, round(y2[-1][1], 3), {"two_minus_effr_bp": None if two_minus_effr is None else round(two_minus_effr, 1)})
    if effr:
        add("US.S4.EFFR", effr, round(effr[-1][1], 3), {})
    for sid, obs in (("US.S6.UST_3M", y3m), ("US.S6.UST_5Y", y5), ("US.S6.UST_30Y", y30),
                     ("US.S6.FWD_1Y1Y", f1y1y), ("US.S6.FWD_2Y1Y", f2y1y), ("US.S6.FWD_5Y5Y", f5y5y),
                     ("US.S6.BE_5Y5Y", be5y5y)):
        if obs:
            add(sid, obs, round(obs[-1][1], 3), {})

    total = 6
    present = sum(1 for x in (y10, real, be, tp, s2s10s, effr) if x)
    return {"label": label, "sublabel": driver, "inputs": inputs, "missing": missing,
            "features": features, "breadth": f"{present} of {total} core inputs present", "veto": False}


OBJECT_RULES = [
    {"id": "US.R1.RATES", "tile": "rates_complex", "title": "US rate complex", "fn": r1_rates, "object": True,
     "inputs": ["US.S6.UST_10Y", "US.S6.UST_10Y_REAL", "US.S6.BREAKEVEN_10Y", "US.S6.TERM_PREM_10Y",
                "US.S6.RN_10Y", "US.S6.SPREAD_2S10S", "US.S6.SPREAD_3M10Y", "US.S6.SPREAD_5S30S",
                "US.S6.CURV_2S5S10S", "US.S6.UST_2Y", "US.S6.UST_3M", "US.S6.UST_5Y", "US.S6.UST_30Y",
                "US.S4.EFFR", "US.S6.FWD_1Y1Y", "US.S6.FWD_2Y1Y", "US.S6.FWD_5Y5Y", "US.S6.BE_5Y5Y"],
     "text": "US rate complex (docs/13). Headline: 10y nominal percentile against trailing 10 years; High at or above 80, Low at or below 20, else Mid. Vector: real stance, inflation compensation and term premium each High/Mid/Low on the same percentile rule; curve Inverted below 0 bp 2s10s, Flat from 0 to below 50, Steep at or above 50; priced path Cuts at or below -25 bp 2y minus EFFR, Hikes at or above +25, else On hold; momentum Rising at or above +15 bp in 63 trading days, Falling at or below -15, else Range-bound, driver real-led or breakeven-led by the larger absolute change; curve momentum Steepening at or above +10 bp, Flattening at or below -10, else Stable. Flags F1 to F6 as in docs/13 section 4. Missing legs are listed; insufficient when the 10y nominal, real or breakeven is absent."},
]


# ---------------------------------------------------------------- vector rules (04_US.md)

MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]
VECTOR_HORIZONS = [("1m", 1), ("3m", 3), ("6m", 6), ("12m", 12)]
VECTOR_HORIZONS_D = [("1m", 21), ("3m", 63), ("6m", 126), ("12m", 252)]


def _month_add(ym: str, n: int) -> str:
    total = int(ym[:4]) * 12 + int(ym[5:7]) - 1 + n
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def _monthly(book: Book, sid: str, as_of: str) -> dict[str, float]:
    """Latest-vintage value by calendar month (YYYY-MM). A missing month stays missing."""
    return {d[:7]: v for d, v in book.upto(sid, as_of)}


def _ann3m(m: dict[str, float]) -> dict[str, float]:
    out = {}
    for ym in sorted(m):
        a, b = m.get(ym), m.get(_month_add(ym, -3))
        if a is not None and b:
            out[ym] = ((a / b) ** 4 - 1.0) * 100.0
    return out


def _yoy(m: dict[str, float]) -> dict[str, float]:
    out = {}
    for ym in sorted(m):
        a, b = m.get(ym), m.get(_month_add(ym, -12))
        if a is not None and b:
            out[ym] = (a / b - 1.0) * 100.0
    return out


def _pct_against(prior: list[float], value: float) -> float | None:
    return round(pct_rank(prior, value), 1) if prior else None


def _median_abs(feat: dict[str, float], horizon: int, latest: str, n: int = 120) -> float | None:
    """Median absolute change for one horizon over the last n pairs, excluding today's pair."""
    vals = []
    for ym in sorted(feat):
        if ym >= latest:
            continue
        prev = feat.get(_month_add(ym, -horizon))
        if prev is not None:
            vals.append(abs(feat[ym] - prev))
    vals = vals[-n:]
    return statistics.median(vals) if vals else None


def _median_abs_daily(obs: list[tuple[str, float]], horizon: int, n: int = 2520) -> float | None:
    vals = []
    for i in range(horizon, len(obs) - 1):
        vals.append(abs(obs[i][1] - obs[i - horizon][1]))
    vals = vals[-n:]
    return statistics.median(vals) if vals else None


def _years_label(n_obs: int, per_year: int) -> str:
    if n_obs >= per_year * 10:
        return "10y"
    return f"{n_obs / per_year:.1f}y"


def _monthly_dimension(feat: dict[str, float], as_of_label: str | None = None) -> dict:
    """Readout for a monthly rate feature: value, percentile against the prior 10 years, word,
    and four changes with the 'little changed' rule (median absolute change for that horizon)."""
    months = sorted(feat)
    if not months:
        return {"value": None, "percentile": None, "label": None, "changes": [], "as_of": None}
    latest = months[-1]
    v = feat[latest]
    prior = [feat[m] for m in months if m < latest][-120:]
    p = _pct_against(prior, v)
    changes = []
    for lab, h in VECTOR_HORIZONS:
        prev = feat.get(_month_add(latest, -h))
        if prev is None:
            changes.append({"label": lab, "text": "n/a", "value": None})
            continue
        d = v - prev
        med = _median_abs(feat, h, latest)
        if med is not None and abs(d) < med:
            text = "little changed"
        else:
            text = f"{d:+.2f} pp"
        changes.append({"label": lab, "text": text, "value": round(d, 3), "median_abs": None if med is None else round(med, 3)})
    return {"value": round(v, 3), "percentile": p, "label": _bucket(p),
            "changes": changes, "as_of": latest, "window": _years_label(len(prior), 12),
            "percentile_window": len(prior)}


def _daily_dimension(obs: list[tuple[str, float]]) -> dict:
    if len(obs) < 64:
        return {"value": None, "percentile": None, "label": None, "changes": [], "as_of": None}
    v = obs[-1][1]
    prior = [x for _, x in obs[max(0, len(obs) - 2521):-1]]
    p = _pct_against(prior, v)
    changes = []
    for lab, h in VECTOR_HORIZONS_D:
        if len(obs) <= h:
            changes.append({"label": lab, "text": "n/a", "value": None})
            continue
        d = v - obs[-1 - h][1]
        med = _median_abs_daily(obs, h)
        if med is not None and abs(d) < med:
            text = "little changed"
        else:
            text = f"{d:+.2f} pp"
        changes.append({"label": lab, "text": text, "value": round(d, 3), "median_abs": None if med is None else round(med, 3)})
    return {"value": round(v, 3), "percentile": p, "label": _bucket(p),
            "changes": changes, "as_of": obs[-1][0], "window": _years_label(len(prior), 252),
            "percentile_window": len(prior)}


def _fmt2(v) -> str:
    return "n/a" if v is None else f"{v:,.2f}".rstrip("0").rstrip(".")


def _rank_text(p) -> str:
    if p is None:
        return "n/a"
    n = int(round(p))
    if 10 <= n % 100 <= 20:
        suf = "th"
    else:
        suf = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"


def v2_inflation(book: Book, as_of: str) -> dict:
    """US inflation vector, 04_US.md section 3. Eight dimensions, each High/Mid/Low on the 10-year
    percentile of its feature, excluding today. Core gauges are 3-month annualized rates."""
    inputs, missing = [], []
    series_map = {
        "core_cpi": "US.S3.CPI_CORE", "core_pce": "US.S3.PCE_CORE",
        "headline_cpi": "US.S3.CPI_HEADLINE", "headline_pce": "US.S3.PCE_HEADLINE",
        "goods": "US.S3.CPI_CORE_GOODS", "services": "US.S3.CPI_CORE_SERVICES",
        "shelter": "US.S3.CPI_SHELTER", "wages": "US.S3.EARNINGS",
    }
    feats, yoys = {}, {}
    for key, sid in series_map.items():
        obs = book.upto(sid, as_of)
        if not obs:
            missing.append(sid)
            continue
        m = {d[:7]: v for d, v in obs}
        feats[key] = _ann3m(m)
        yoys[key] = _yoy(m)
        inputs.append(_input(sid, obs, round(obs[-1][1], 3),
                             {"ann3m": round(feats[key][max(feats[key])], 2) if feats[key] else None}, None))
    be_obs = book.upto("US.S6.BREAKEVEN_10Y", as_of)
    if not be_obs:
        missing.append("US.S6.BREAKEVEN_10Y")
    else:
        inputs.append(_input("US.S6.BREAKEVEN_10Y", be_obs, round(be_obs[-1][1], 3),
                             {"percentile": _daily_dimension(be_obs)["percentile"]}, None))
    y10 = book.upto("US.S6.UST_10Y", as_of)
    r10 = book.upto("US.S6.UST_10Y_REAL", as_of)
    if y10:
        inputs.append(_input("US.S6.UST_10Y", y10, round(y10[-1][1], 3), {}, None))
    if r10:
        inputs.append(_input("US.S6.UST_10Y_REAL", r10, round(r10[-1][1], 3), {}, None))

    if "core_cpi" not in feats or "core_pce" not in feats or not feats["core_cpi"] or not feats["core_pce"]:
        return {"label": "insufficient", "sublabel": None, "inputs": inputs, "missing": missing,
                "features": {}, "breadth": "insufficient", "veto": False}

    dims = {}
    for key in series_map:
        if key in feats and feats[key]:
            dims[key] = _monthly_dimension(feats[key])
        else:
            dims[key] = {"value": None, "percentile": None, "label": None, "changes": [], "as_of": None}
    dims["breakeven"] = _daily_dimension(be_obs) if be_obs else {
        "value": None, "percentile": None, "label": None, "changes": [], "as_of": None}

    def chg(key, h):
        ch = next((c for c in dims[key]["changes"] if c["label"] == h), None)
        return None if ch is None else ch.get("value")

    # y/y beside the core gauges
    for key in ("core_cpi", "core_pce"):
        ym = sorted(yoys.get(key, {}))
        yoy_v = yoys[key][ym[-1]] if ym else None
        yoy_p = _pct_against([yoys[key][m] for m in ym if m < ym[-1]][-120:], yoy_v) if yoy_v is not None else None
        dims[key]["yoy"] = None if yoy_v is None else round(yoy_v, 2)
        dims[key]["yoy_percentile"] = yoy_p

    # Display text for each vector row: value, position against its own window, and the word.
    for key in series_map:
        d = dims[key]
        if d.get("value") is not None:
            d["value_text"] = f"{_fmt2(d['value'])}%"
            pos = f"{_rank_text(d.get('percentile'))} of {d.get('window') or '10y'}"
            if key in ("core_cpi", "core_pce") and d.get("yoy") is not None:
                pos += f"; y/y {_fmt2(d['yoy'])}%, {_rank_text(d.get('yoy_percentile'))}"
            d["position_text"] = pos
        else:
            d["value_text"] = "n/a"
            d["position_text"] = "n/a"
    bd = dims["breakeven"]
    if bd.get("value") is not None:
        bd["value_text"] = f"{_fmt2(bd['value'])}%"
        bd["position_text"] = f"{_rank_text(bd.get('percentile'))} of {bd.get('window') or '10y'}"
    else:
        bd["value_text"] = "n/a"
        bd["position_text"] = "n/a"
    # Headline row carries CPI and PCE side by side; its word follows CPI (named in the tooltip).
    hc, hp = dims["headline_cpi"], dims["headline_pce"]
    dims["headline"] = {
        "value": hc.get("value"), "percentile": hc.get("percentile"), "label": hc.get("label"),
        "value_text": f"CPI {_fmt2(hc.get('value'))}%, PCE {_fmt2(hp.get('value'))}%",
        "position_text": f"CPI {_rank_text(hc.get('percentile'))} of {hc.get('window') or '10y'}; "
                         f"PCE {_rank_text(hp.get('percentile'))} of {hp.get('window') or '10y'}",
        "changes": hc.get("changes") or [], "as_of": hc.get("as_of"),
        "window": hc.get("window"), "percentile_window": hc.get("percentile_window"),
    }

    label = dims["core_cpi"]["label"] or "Mid"

    # The 12-month base gap: a month never published leaves the 12-month rate a year later blank.
    gap_note = "Both core gauges have a 12-month base."
    core_months = sorted(feats["core_cpi"])
    if core_months:
        latest_m = core_months[-1]
        all_m = set(core_months)
        first_m = _month_add(core_months[0], 3)
        y, mo = int(first_m[:4]), int(first_m[5:7])
        end_y, end_mo = int(latest_m[:4]), int(latest_m[5:7])
        gaps = []
        while (y, mo) <= (end_y, end_mo):
            ym = f"{y}-{mo:02d}"
            if ym not in all_m:
                later = _month_add(ym, 12)
                if later <= latest_m:
                    gaps.append((ym, later))
            mo += 1
            if mo == 13:
                y, mo = y + 1, 1
        if gaps:
            parts = []
            for ym, later in gaps[-2:]:
                m1 = MONTH_NAMES[int(ym[5:7]) - 1]
                m2 = MONTH_NAMES[int(later[5:7]) - 1]
                parts.append(f"{m1} {ym[:4]} was never published, so the 12-month rate for {m2} {later[:4]} is blank.")
            gap_note = " ".join(parts)

    # Change sentences, built from the numbers so the wording follows the data.
    c3, p3 = chg("core_cpi", "3m"), chg("core_pce", "3m")
    c12, p12 = chg("core_cpi", "12m"), chg("core_pce", "12m")
    def _dir(x):
        return "faster" if (x or 0) > 0 else ("slower" if (x or 0) < 0 else "unchanged")
    if c3 is not None and p3 is not None:
        if c3 > 0 and p3 > 0:
            s3 = f"Both are faster than three months ago, by about {abs((c3 + p3) / 2):.1f} points."
        elif c3 < 0 and p3 < 0:
            s3 = f"Both are slower than three months ago, by about {abs((c3 + p3) / 2):.1f} points."
        else:
            s3 = f"Core CPI is {_dir(c3)} than three months ago and core PCE is {_dir(p3)}."
    else:
        s3 = "The three-month change is not available for both core gauges."
    if c12 is not None and p12 is not None:
        if c12 > 0 and p12 > 0:
            s12 = "Both are faster than a year ago."
        elif c12 < 0 and p12 < 0:
            s12 = "Both are slower than a year ago."
        else:
            s12 = f"Against a year ago, core CPI is {_dir(c12)} and core PCE is {_dir(p12)}."
    else:
        s12 = "The 12-month comparison is blank for at least one core gauge."
    core_change_sentence = f"{s3} {s12}"

    be_chg = chg("breakeven", "3m")
    if be_chg is None:
        be_change_sentence = "the three-month change is not available"
    elif abs(be_chg) < 0.005:
        be_change_sentence = "little changed over three months"
    else:
        be_change_sentence = f"{abs(be_chg):.2f} points {'lower' if be_chg < 0 else 'higher'} than three months ago"

    # Identity: nominal = real + breakeven (within 0.01 on the rates page; same check here).
    identity = None
    if y10 and r10 and be_obs:
        identity = round(y10[-1][1] - r10[-1][1] - be_obs[-1][1], 4)

    # Read-change flags: the tile rule's own thresholds (US.T2.INFLATION).
    flags = []
    ann_c = dims["core_cpi"]["value"]
    ann_p = dims["core_pce"]["value"]
    if ann_c is not None:
        flags.append({"id": "F1", "text": "Core CPI 3-month annualized below 2.5%",
                      "active": ann_c <= 2.5, "value": round(ann_c, 2), "unit": "%"})
        flags.append({"id": "F2", "text": "Core CPI 3-month annualized below 2.0%",
                      "active": ann_c <= 2.0, "value": round(ann_c, 2), "unit": "%"})
    if ann_p is not None:
        flags.append({"id": "F3", "text": "Core PCE 3-month annualized below 2.5%",
                      "active": ann_p <= 2.5, "value": round(ann_p, 2), "unit": "%"})
        flags.append({"id": "F4", "text": "Core PCE 3-month annualized below 2.0%",
                      "active": ann_p <= 2.0, "value": round(ann_p, 2), "unit": "%"})
    if be_chg is not None:
        flags.append({"id": "F5", "text": "10y breakeven 3-month change at least +0.20 points",
                      "active": be_chg >= 0.20, "value": round(be_chg, 2), "unit": "pp"})
    be_p = dims["breakeven"].get("percentile")
    if be_p is not None:
        flags.append({"id": "F6", "text": "10y breakeven at or above the 80th percentile",
                      "active": be_p >= 80, "value": be_p, "unit": "th"})
        flags.append({"id": "F7", "text": "10y breakeven at or below the 40th percentile",
                      "active": be_p <= 40, "value": be_p, "unit": "th"})

    # Cross section: component 12-month rates side by side, now, three months ago, a year ago.
    cross_rows = []
    comps = [("Headline CPI", "headline_cpi"), ("Core CPI", "core_cpi"), ("Food CPI", "food"),
             ("Energy CPI", "energy"), ("Core goods CPI", "goods"), ("Core services CPI", "services"),
             ("Shelter CPI", "shelter"), ("Headline PCE", "headline_pce"), ("Core PCE", "core_pce")]
    # food and energy rates are legs only; compute their 12-month rates here for the table
    for lab_sid, key in (("US.S3.CPI_FOOD", "food"), ("US.S3.CPI_ENERGY", "energy")):
        if key not in yoys:
            obs = book.upto(lab_sid, as_of)
            if obs:
                yoys[key] = _yoy({d[:7]: v for d, v in obs})
    for label_row, key in comps:
        y = yoys.get(key) or {}
        ms = sorted(y)
        if not ms:
            continue
        last = ms[-1]
        cross_rows.append({
            "tenor": label_row, "now": round(y[last], 2),
            "3m": round(y[_month_add(last, -3)], 2) if _month_add(last, -3) in y else None,
            "12m": round(y[_month_add(last, -12)], 2) if _month_add(last, -12) in y else None,
        })

    scalars = {
        "core_cpi_ann": _fmt2(ann_c), "core_cpi_pct": _rank_text(dims["core_cpi"]["percentile"]),
        "core_cpi_yoy": _fmt2(dims["core_cpi"].get("yoy")),
        "core_cpi_yoy_pct": _rank_text(dims["core_cpi"].get("yoy_percentile")),
        "core_pce_ann": _fmt2(ann_p), "core_pce_pct": _rank_text(dims["core_pce"]["percentile"]),
        "core_pce_yoy": _fmt2(dims["core_pce"].get("yoy")),
        "core_pce_yoy_pct": _rank_text(dims["core_pce"].get("yoy_percentile")),
        "headline_cpi_ann": _fmt2(dims["headline_cpi"]["value"]),
        "headline_pce_ann": _fmt2(dims["headline_pce"]["value"]),
        "goods_ann": _fmt2(dims["goods"]["value"]), "services_ann": _fmt2(dims["services"]["value"]),
        "shelter_ann": _fmt2(dims["shelter"]["value"]), "wages_ann": _fmt2(dims["wages"]["value"]),
        "be": _fmt2(dims["breakeven"]["value"]), "be_pct": _rank_text(be_p),
        "be_chg3m": "n/a" if be_chg is None else f"{be_chg:+.2f}",
        "core_cpi_chg3m": "n/a" if c3 is None else f"{c3:+.2f}",
        "core_pce_chg3m": "n/a" if p3 is None else f"{p3:+.2f}",
        "core_change_sentence": core_change_sentence,
        "be_change_sentence": be_change_sentence,
        "yoy_gap_note": gap_note,
        "disagreement_gap": _fmt2(None if dims["core_cpi"].get("yoy") is None or dims["core_pce"].get("yoy") is None
                                   else abs(dims["core_cpi"]["yoy"] - dims["core_pce"]["yoy"])),
    }
    features = {
        "dimensions": dims,
        "flags": flags,
        "identities": {"breakeven_identity_pp": identity},
        "scalars": scalars,
        "cross_rows": cross_rows,
        "core_cpi_ann3m": ann_c,
        "core_cpi_percentile": dims["core_cpi"]["percentile"],
        "core_pce_ann3m": ann_p,
        "breakeven_percentile": be_p,
    }
    core_present = sum(1 for k in series_map if k in feats) + (1 if be_obs else 0)
    return {"label": label, "sublabel": None, "inputs": inputs, "missing": missing,
            "features": features, "breadth": f"{core_present} of {len(series_map) + 1} core inputs present",
            "veto": False}


OBJECT_RULES.append(
    {"id": "US.V2.INFLATION", "tile": "inflation_vector", "title": "US inflation", "fn": v2_inflation,
     "object": True,
     "inputs": ["US.S3.CPI_CORE", "US.S3.PCE_CORE", "US.S3.CPI_HEADLINE", "US.S3.PCE_HEADLINE",
                "US.S3.CPI_CORE_GOODS", "US.S3.CPI_CORE_SERVICES", "US.S3.CPI_SHELTER",
                "US.S3.EARNINGS", "US.S6.BREAKEVEN_10Y", "US.S6.UST_10Y", "US.S6.UST_10Y_REAL"],
     "text": "US inflation vector (04_US.md section 3). Words in vectors: High at or above the 80th percentile, Low at or below the 20th, else Mid; ten years, excluding today, or the full history if shorter, with the length printed. A change smaller than the median absolute change for that horizon reads 'little changed'. Dimensions: Core, CPI: 3-month annualized, y/y beside it. Core, PCE: same. Headline: CPI and PCE. Goods: core goods CPI. Services: core services CPI. Shelter: shelter CPI. Wages: hourly earnings, 3-month annualized. Market compensation: 10-year breakeven. Headline word: percentile of core CPI 3-month annualized. Identity: 10y nominal minus 10y real equals 10y breakeven. Flags F1 to F7: core CPI and core PCE 3-month annualized below 2.5 and 2.0 percent; 10y breakeven 3-month change at least +0.20 points; 10y breakeven percentile at or above 80 or at or below 40."},
)


def rule_hash(rule: dict) -> str:
    return hashlib.sha256(canonical({"id": rule["id"], "version": RULE_VERSION, "text": rule["text"],
                                     "inputs": rule["inputs"]}).encode("utf-8")).hexdigest()


def month_ends(start: str, end: str) -> list[str]:
    y, m = int(start[:4]), int(start[5:7])
    ey, em = int(end[:4]), int(end[5:7])
    out = []
    while (y, m) <= (ey, em):
        d = calendar.monthrange(y, m)[1]
        out.append(f"{y}-{m:02d}-{d:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def evaluate(conn: sqlite3.Connection, history_start: str = "2022-01-01", as_ofs=None,
             trial_ids: dict[str, str] | None = None, record_kind: str = "rule",
             rule_ids: set[str] | None = None) -> list[dict]:
    """Evaluate rules and append only new state records. Existing records are never edited."""
    book = Book(conn)
    latest = max((r[0] for rows in book.rows.values() for r in rows), default=None)
    if not latest:
        return []
    if as_ofs is None:
        as_ofs = month_ends(history_start, latest[:7] + "-01")
        as_ofs = sorted(set(d for d in as_ofs if d <= latest) | {latest})
    trial_ids = trial_ids or {}
    computed_at = utcnow()
    reg = series_by_id()
    records = []
    for rule in RULES + OBJECT_RULES:
        if rule_ids is not None and rule["id"] not in rule_ids:
            continue
        rh = rule_hash(rule)
        prev = conn.execute(
            "SELECT definition_sha256 FROM state_rule WHERE rule_id=? AND version=?",
            (rule["id"], RULE_VERSION),
        ).fetchone()
        if prev and prev["definition_sha256"] != rh:
            # A frozen rule never changes in place. Any change to a threshold, window, label map
            # or input list needs a new version and its own rule_trial row (docs/12 section 9.3).
            raise RuntimeError(
                f"Rule {rule['id']} v{RULE_VERSION} changed. A frozen rule never changes in place: "
                "bump the version and add a new rule_trial row first (docs/12 section 9.3)."
            )
        conn.execute(
            """INSERT OR REPLACE INTO state_rule (rule_id, version, definition_sha256, state_kind,
                 inputs, formula, thresholds, window, label_map, effective_from, notes)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (rule["id"], RULE_VERSION, rh, "rule", json.dumps(rule["inputs"]), rule["text"],
             "docs/12", "10y percentile window; 3m change; 63 trading days", "", "2026-12-23", ""),
        )
        stale_cache: dict[str, list[dict]] = {}
        for as_of in as_ofs:
            res = rule["fn"](book, as_of)
            if res["label"] == "insufficient":
                continue
            used = [book.latest_pub(i["series_id"], as_of) for i in res["inputs"]]
            used = [p for p in used if p]
            data_cutoff = max(used) if used else as_of
            ev = {"features": res["features"], "sublabel": res["sublabel"], "inputs": res["inputs"],
                  "breadth": res["breadth"], "missing": res["missing"], "veto": res["veto"]}
            if res.get("missing_reasons"):
                ev["missing_reasons"] = res["missing_reasons"]
            if res.get("gap_months"):
                ev["gap_months"] = res["gap_months"]
            # ragged edge and staleness per series (D-048, return 01 section 2)
            ragged = []
            for i in res["inputs"]:
                sid = i["series_id"]
                if not i["obs_date"]:
                    ragged.append({"series_id": sid, "last_obs_date": None, "period_end": None,
                                   "age_days": None, "lag_days": None, "lag_basis": None, "lag_n": 0,
                                   "release_interval_days": None, "grace_days": None,
                                   "stale_after_days": None, "next_release_expected": None,
                                   "stale": False, "stale_reason": None, "freq": None})
                    continue
                ragged.append(series_staleness(book, sid, i["obs_date"], as_of, reg, stale_cache))
            ev["ragged_edge"] = {"as_of": as_of, "data_cutoff": data_cutoff, "inputs": ragged,
                                 "oldest_input_age_days": max((r["age_days"] or 0) for r in ragged) if ragged else None,
                                 "stale_count": sum(1 for r in ragged if r["stale"])}
            hard_stale = bool(ragged) and all(r["stale"] for r in ragged)
            ev["stale"] = hard_stale
            label = "stale" if hard_stale else res["label"]
            sublabel = None if hard_stale else res["sublabel"]
            rec = {"rule_id": rule["id"], "rule_version": RULE_VERSION, "entity": "US", "as_of": as_of,
                   "data_cutoff": data_cutoff, "computed_at": computed_at, "record_kind": record_kind,
                   "label": label, "sublabel": sublabel,
                   "inputs_hash": hashlib.sha256(canonical(ev["inputs"]).encode()).hexdigest()[:16],
                   "evidence": ev, "rule_sha256": rh, "tile": rule["tile"], "title": rule["title"],
                   "trial_id": trial_ids.get(rule["id"]) or ""}
            records.append(rec)
            conn.execute(
                """INSERT OR IGNORE INTO state_record (rule_id, rule_version, entity, as_of, data_cutoff,
                     computed_at, record_kind, label, inputs_hash, evidence, rule_sha256, trial_id)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (rec["rule_id"], rec["rule_version"], rec["entity"], rec["as_of"], rec["data_cutoff"],
                 rec["computed_at"], rec["record_kind"], rec["label"], rec["inputs_hash"],
                 json.dumps(ev, ensure_ascii=False), rec["rule_sha256"], rec["trial_id"]),
            )
        conn.commit()
    return records
