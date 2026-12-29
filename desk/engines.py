"""Deferred data for the step 8c engines (curve, split, what-if, rules).

Only stored figures are exported. Weekly rows are the last observation of each ISO week
over the object window, so gaps stay gaps and no value is interpolated.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path

from .config import SITE_DATA, TODAY, utcnow

CURVE_TENORS = ["3M", "6M", "1Y", "2Y", "3Y", "5Y", "7Y", "10Y", "20Y", "30Y"]
CURVE_SIDS = {f"UST_{t}": f"US.S6.UST_{t}" for t in CURVE_TENORS}
PART_SIDS = {
    "UST_10Y": "US.S6.UST_10Y",
    "UST_10Y_REAL": "US.S6.UST_10Y_REAL",
    "BREAKEVEN_10Y": "US.S6.BREAKEVEN_10Y",
    "RN_10Y": "US.S6.RN_10Y",
    "TERM_PREM_10Y": "US.S6.TERM_PREM_10Y",
    "UST_2Y": "US.S6.UST_2Y",
    "EFFR": "US.S4.EFFR",
}
# Cut-offs quoted verbatim from the frozen US.R1.RATES rule text (docs/13).
# The values are filled from rates.json (the rule's own features), never hardcoded.
RATES_RULE_SLIDERS = [
    {"key": "y10_pct", "label": "10-year level", "unit": "th percentile", "kind": "percentile",
     "value": None, "min": 0, "max": 100, "step": 0.1, "cuts": [20, 80],
     "words": ["Low", "Mid", "High"], "lower_strict": False,
     "rule": "High at or above 80, Low at or below 20, else Mid"},
    {"key": "real_pct", "label": "Real part", "unit": "th percentile", "kind": "percentile",
     "value": None, "min": 0, "max": 100, "step": 0.1, "cuts": [20, 80],
     "words": ["Low", "Mid", "High"], "lower_strict": False,
     "rule": "High at or above 80, Low at or below 20, else Mid"},
    {"key": "be_pct", "label": "Inflation part", "unit": "th percentile", "kind": "percentile",
     "value": None, "min": 0, "max": 100, "step": 0.1, "cuts": [20, 80],
     "words": ["Low", "Mid", "High"], "lower_strict": False,
     "rule": "High at or above 80, Low at or below 20, else Mid"},
    {"key": "tp_pct", "label": "Term premium", "unit": "th percentile", "kind": "percentile",
     "value": None, "min": 0, "max": 100, "step": 0.1, "cuts": [20, 80],
     "words": ["Low", "Mid", "High"], "lower_strict": False,
     "rule": "High at or above 80, Low at or below 20, else Mid"},
    {"key": "curve_bp", "label": "Curve gap, 2s10s", "unit": "bp", "kind": "bp",
     "value": None, "min": -120, "max": 180, "step": 1, "cuts": [0, 50],
     "words": ["Inverted", "Flat", "Steep"], "lower_strict": True,
     "rule": "Inverted below 0 bp, Flat from 0 to below 50, Steep at or above 50"},
    {"key": "path_bp", "label": "2-year minus Fed rate", "unit": "bp", "kind": "bp",
     "value": None, "min": -150, "max": 150, "step": 1, "cuts": [-25, 25],
     "words": ["Cuts", "On hold", "Hikes"], "lower_strict": False,
     "rule": "Cuts at or below -25 bp, Hikes at or above +25, else On hold"},
    {"key": "mom_bp", "label": "10-year, 63-day move", "unit": "bp", "kind": "bp",
     "value": None, "min": -100, "max": 100, "step": 1, "cuts": [-15, 15],
     "words": ["Falling", "Range-bound", "Rising"], "lower_strict": False,
     "rule": "Rising at or above +15 bp, Falling at or below -15, else Range-bound"},
    {"key": "curve_mom_bp", "label": "Curve, 63-day move", "unit": "bp", "kind": "bp",
     "value": None, "min": -60, "max": 60, "step": 1, "cuts": [-10, 10],
     "words": ["Flattening", "Stable", "Steepening"], "lower_strict": False,
     "rule": "Steepening at or above +10 bp, Flattening at or below -10, else Stable"},
]
# Slider value <- feature name in rates.json.
SLIDER_FEATURES = {
    "y10_pct": "ust10y_percentile",
    "real_pct": "real_10y_percentile",
    "be_pct": "breakeven_10y_percentile",
    "tp_pct": "term_premium_10y_percentile",
    "curve_bp": "spread_2s10s_bp",
    "path_bp": "two_minus_effr_bp",
    "mom_bp": "ust10y_chg63_bp",
    "curve_mom_bp": "spread_2s10s_chg63_bp",
}


def _rates_doc(out_dir: Path) -> dict:
    path = out_dir / "rates.json"
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _rule_sliders(out_dir: Path) -> list[dict]:
    """Fill the slider start values from the stored rule features in rates.json."""
    feats = (_rates_doc(out_dir).get("read") or {}).get("evidence", {}).get("features", {}) or {}
    out = []
    for s in RATES_RULE_SLIDERS:
        row = dict(s)
        v = feats.get(SLIDER_FEATURES[s["key"]])
        row["value"] = None if v is None else round(float(v), 1)
        out.append(row)
    return out


def _weekly_dates(conn, since: str, anchor: str = "US.S6.UST_10Y") -> list[str]:
    rows = conn.execute(
        "SELECT obs_date FROM observation WHERE series_id=? AND obs_date>=? "
        "GROUP BY obs_date ORDER BY obs_date", (anchor, since),
    ).fetchall()
    out, last_week = [], None
    for r in rows:
        d = r["obs_date"]
        week = date.fromisoformat(d).isocalendar()[:2]
        if week == last_week:
            out[-1] = d  # the last stored observation of that ISO week
        else:
            out.append(d)
            last_week = week
    return out


def _lookup(conn, sid: str, dates: list[str]) -> list[float | None]:
    rows = conn.execute(
        "SELECT obs_date, value FROM observation WHERE series_id=? ORDER BY obs_date, published_at", (sid,),
    ).fetchall()
    by_date: dict[str, float] = {}
    for r in rows:
        by_date[r["obs_date"]] = r["value"]
    return [by_date.get(d) for d in dates]


def export_engines(conn: sqlite3.Connection, out_dir: Path = SITE_DATA,
                   as_of: str | None = None, window_years: int = 10) -> dict:
    """Write engines/rates.json from stored weekly dates. No interpolation.

    The date is the same data cut-off the page states (rates.json), never a later day.
    """
    as_of = as_of or _rates_doc(out_dir).get("as_of") or TODAY
    since = f"{int(as_of[:4]) - window_years}-01-01"
    dates = _weekly_dates(conn, since)
    curve = {k: _lookup(conn, sid, dates) for k, sid in CURVE_SIDS.items()}
    parts = {k: _lookup(conn, sid, dates) for k, sid in PART_SIDS.items()}
    payload = {
        "generated_at": utcnow(), "as_of": as_of, "window_years": window_years,
        "dates": dates, "curve": curve, "parts": parts,
        "rules": _rule_sliders(out_dir),
        "note": "Weekly last stored observation per ISO week. Gaps stay gaps. Curve and parts are stored figures, not estimates.",
    }
    folder = out_dir / "engines"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "rates.json"
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    path.write_text(text, encoding="utf-8")
    return {"file": str(path.relative_to(out_dir)), "bytes": len(text.encode("utf-8")),
            "weeks": len(dates), "curve_tenors": len(curve), "parts": len(parts)}
