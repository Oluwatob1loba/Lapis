"""Naive benchmarks for the US state rules (docs/12 section 9.5).

Each frozen rule is reported against two naive benchmarks:
- persistence: the label repeats last month's label
- always-modal: the most frequent label in the sample

Also reported: label frequencies, median run length, one-month flip rate, and the
hit rate after a label change (did the rule's reference feature move the same way
over the next 3 months) against a 50 percent coin flip. Nothing here changes a
threshold or a rule. The numbers are reported as they are.
"""
from __future__ import annotations

import json
import sqlite3
import statistics
from datetime import date

from .config import utcnow

HORIZON_MONTHS = 3

# Order of the labels from weakest to strongest reading, so a label change has a direction.
ORDINAL = {
    "US.T1.GROWTH_SLACK": {"Contracting": -1, "Neutral": 0, "Expanding": 1},
    "US.T2.INFLATION": {"Easing": -1, "Sticky": 0, "Rising": 1},
    "US.T3.POLICY_LIQUIDITY": {"Easing": -1, "On hold": 0, "Tightening": 1},
    "US.T4.EXTERNAL": {"Weakening": -1, "Steady": 0, "Strengthening": 1},
    "US.T5.MARKET_PRICING": {"Falling": -1, "Range-bound": 0, "Rising": 1},
}

TRIAL = {
    "US.T1.GROWTH_SLACK": "RT-US-001",
    "US.T2.INFLATION": "RT-US-002",
    "US.T3.POLICY_LIQUIDITY": "RT-US-003",
    "US.T4.EXTERNAL": "RT-US-004",
    "US.T5.MARKET_PRICING": "RT-US-005",
}

REFERENCE = {
    "US.T1.GROWTH_SLACK": ("score_sum", "Sum of the four gauge scores (the composite the rule reads)"),
    "US.T2.INFLATION": ("hot_minus_cool", "Hot gauges minus cool gauges (the composite the rule reads)"),
    "US.T3.POLICY_LIQUIDITY": ("effr_chg3m_bp", "3-month change in EFFR, basis points"),
    "US.T4.EXTERNAL": ("dollar_chg3m_pct", "3-month change in the broad dollar, percent"),
    "US.T5.MARKET_PRICING": ("ust10y_chg63_bp", "63-trading-day change in the 10y yield, basis points"),
}

# Object rules (docs/13). Reported separately from the five tile rules.
OBJECT_ORDINAL = {
    "US.R1.RATES": {"Low": -1, "Mid": 0, "High": 1},
}
OBJECT_TRIAL = {
    "US.R1.RATES": "RT-US-007",
}
OBJECT_REFERENCE = {
    "US.R1.RATES": ("ust10y_level", "10-year nominal yield level, percent"),
}

VINTAGE_NOTE = ("Latest-vintage values with publication dates from agency release calendars or first-seen "
                "observation, safe assumed where no file exists; calendar-month lookup, no interpolation; "
                "the RTDSM archive is not wired yet, so this is not a vintage-first replay.")


def _input_feature(ev: dict, series_id, key: str):
    """Read a feature from an evidence input. Stored records are append-only, so a reader takes
    either the old base id or the current derived id (US.T4.EXTERNAL uses both)."""
    ids = [series_id] if isinstance(series_id, str) else list(series_id)
    for i in ev.get("inputs", []):
        if i.get("series_id") in ids:
            v = (i.get("feature") or {}).get(key)
            if v is not None:
                return v
    return None


def reference_value(rule_id: str, ev: dict):
    """The numeric feature whose direction a label change is supposed to call."""
    f = ev.get("features") or {}
    if rule_id in OBJECT_REFERENCE:
        return f.get(OBJECT_REFERENCE[rule_id][0])
    if rule_id == "US.T1.GROWTH_SLACK":
        return f.get("score_sum")
    if rule_id == "US.T2.INFLATION":
        if f.get("hot") is None or f.get("cool") is None:
            return None
        return f["hot"] - f["cool"]
    if rule_id == "US.T3.POLICY_LIQUIDITY":
        return _input_feature(ev, "US.S4.EFFR", "chg3m_bp")
    if rule_id == "US.T4.EXTERNAL":
        return _input_feature(ev, ("US.S5.DOLLAR_BROAD_CHG3M", "US.S5.DOLLAR_BROAD"), "chg3m_pct")
    if rule_id == "US.T5.MARKET_PRICING":
        return _input_feature(ev, "US.S6.UST_10Y", "chg63_bp")
    return None


def summarize(rule_id: str, rows: list[dict]) -> dict:
    """rows: [{as_of, label, ref}] in date order. Returns the benchmark report."""
    ordmap = ORDINAL.get(rule_id) or OBJECT_ORDINAL[rule_id]
    trial_id = TRIAL.get(rule_id) or OBJECT_TRIAL.get(rule_id)
    ref_label = (REFERENCE.get(rule_id) or OBJECT_REFERENCE[rule_id])[1]
    clean = [r for r in rows if r.get("label") in ordmap]
    stale = sum(1 for r in rows if r.get("label") == "stale")
    incomplete = sum(1 for r in clean if r.get("incomplete"))
    n = len(clean)
    out: dict = {
        "rule_id": rule_id, "trial_id": trial_id,
        "sample": {"start": clean[0]["as_of"] if clean else None, "end": clean[-1]["as_of"] if clean else None,
                   "months": n, "stale_months": stale, "months_missing_an_input": incomplete},
        "vintage_policy": VINTAGE_NOTE,
    }
    if n == 0:
        return out
    counts: dict[str, int] = {}
    for r in clean:
        counts[r["label"]] = counts.get(r["label"], 0) + 1
    out["labels"] = {k: {"count": v, "share": round(v / n, 4)} for k, v in
                     sorted(counts.items(), key=lambda kv: -kv[1])}
    modal = max(counts.items(), key=lambda kv: (kv[1], -ordmap[kv[0]]))[0]
    out["modal_label"] = modal
    out["modal_share"] = round(counts[modal] / n, 4)

    # runs of identical labels
    runs: list[int] = []
    cur = 1
    for a, b in zip(clean, clean[1:]):
        if a["label"] == b["label"]:
            cur += 1
        else:
            runs.append(cur)
            cur = 1
    runs.append(cur)
    out["runs"] = {"count": len(runs), "median_months": float(statistics.median(runs)),
                   "max_months": max(runs)}

    pairs = list(zip(clean, clean[1:]))
    same = sum(1 for a, b in pairs if a["label"] == b["label"])
    out["persistence_share"] = round(same / len(pairs), 4) if pairs else None
    out["flip_rate"] = round(1.0 - out["persistence_share"], 4) if pairs else None

    # hit rate after a label change: did the reference feature move the same way 3 months later
    hits = total = flat = 0
    for i in range(1, n):
        d = ordmap[clean[i]["label"]] - ordmap[clean[i - 1]["label"]]
        if d == 0:
            continue
        if i + HORIZON_MONTHS >= n:
            break
        a, b = clean[i].get("ref"), clean[i + HORIZON_MONTHS].get("ref")
        if a is None or b is None:
            continue
        delta = b - a
        total += 1
        if delta == 0:
            flat += 1
        elif (delta > 0) == (d > 0):
            hits += 1
    out["hit_rate"] = {
        "horizon_months": HORIZON_MONTHS, "n": total, "hits": hits, "flat": flat,
        "rate": round(hits / total, 4) if total else None, "coin_flip": 0.5,
        "reference_feature": ref_label,
    }
    return out


def _rows_for(conn: sqlite3.Connection, rule_id: str) -> list[dict]:
    rows = []
    for r in conn.execute(
        "SELECT as_of, label, evidence FROM v_state_current WHERE rule_id=? ORDER BY as_of",
        (rule_id,),
    ):
        try:
            ev = json.loads(r["evidence"])
        except (TypeError, ValueError):
            ev = {}
        incomplete = bool(ev.get("missing")) or ev.get("sublabel") == "insufficient"
        rows.append({"as_of": r["as_of"], "label": r["label"], "incomplete": incomplete,
                     "ref": reference_value(rule_id, ev)})
    return rows


def compute(conn: sqlite3.Connection) -> dict:
    """Build the benchmark report for every tile rule from the stored state records."""
    return {rule_id: summarize(rule_id, _rows_for(conn, rule_id)) for rule_id in ORDINAL}


def compute_object(conn: sqlite3.Connection, rule_id: str) -> dict:
    """Benchmark report for an object rule (docs/13)."""
    return summarize(rule_id, _rows_for(conn, rule_id))


def record(conn: sqlite3.Connection) -> dict:
    """Compute the report and write it to the rule_trial rows (outcome 'evaluated').
    The evaluation reports numbers; it does not promote or demote a rule."""
    report = compute(conn)
    now = utcnow()
    for rule_id, rep in report.items():
        tid = TRIAL.get(rule_id)
        if not tid:
            continue
        notes = ("First evaluation 2026-12-23: reported against naive benchmarks; not a pass or fail. "
                 + VINTAGE_NOTE)
        conn.execute(
            "UPDATE rule_trial SET metrics_json=?, outcome='evaluated', notes=? WHERE trial_id=?",
            (json.dumps(rep, ensure_ascii=False), notes, tid),
        )
    conn.commit()
    return report


def record_object(conn: sqlite3.Connection, rule_id: str = "US.R1.RATES") -> dict:
    """Write the object rule benchmark to its trial row."""
    rep = compute_object(conn, rule_id)
    tid = OBJECT_TRIAL.get(rule_id)
    if tid:
        notes = ("First evaluation 2026-12-24: reported against naive benchmarks; not a pass or fail. "
                 + VINTAGE_NOTE)
        conn.execute(
            "UPDATE rule_trial SET metrics_json=?, outcome='evaluated', notes=? WHERE trial_id=?",
            (json.dumps(rep, ensure_ascii=False), notes, tid),
        )
        conn.commit()
    return rep
