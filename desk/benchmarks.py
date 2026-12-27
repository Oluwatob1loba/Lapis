"""Naive benchmarks for the US state rules (docs/12 section 9.5).

Each frozen rule is reported against two naive benchmarks:
- persistence: the label repeats last month's label
- always-modal: the most frequent label in the sample

Also reported: label frequencies, median run length, one-month flip rate, and the
hit rate after a label change (did the rule's reference feature move the same way
over the next 3 months) beside the chance rate from shuffling the feature's own
monthly changes 1,000 times with a fixed seed (P-10). Nothing here changes a
threshold or a rule. The numbers are reported as they are.
"""
from __future__ import annotations

import json
import random
import sqlite3
import statistics
from datetime import date

from .config import utcnow

HORIZON_MONTHS = 3
CHANCE_RUNS = 1000
CHANCE_SEED = 20261227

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

# Object rules (docs/13, 04_US.md). Reported separately from the five tile rules.
OBJECT_ORDINAL = {
    "US.R1.RATES": {"Low": -1, "Mid": 0, "High": 1},
    "US.V1.GROWTH": {"Low": -1, "Mid": 0, "High": 1},
    "US.V2.INFLATION": {"Low": -1, "Mid": 0, "High": 1},
    "US.V4.EXTERNAL": {"Low": -1, "Mid": 0, "High": 1},
    "US.V5.BALANCE_SHEET": {"Low": -1, "Mid": 0, "High": 1},
}
OBJECT_TRIAL = {
    "US.R1.RATES": "RT-US-007",
    "US.V1.GROWTH": "RT-US-008",
    "US.V2.INFLATION": "RT-US-009",
    "US.V4.EXTERNAL": "RT-US-011",
    "US.V5.BALANCE_SHEET": "RT-US-012",
}
OBJECT_REFERENCE = {
    "US.R1.RATES": ("ust10y_level", "10-year nominal yield level, percent"),
    "US.V1.GROWTH": ("gdp_qq", "Real GDP, q/q annual rate, percent"),
    "US.V2.INFLATION": ("core_cpi_ann3m", "Core CPI 3-month annualized rate, percent"),
    "US.V4.EXTERNAL": ("broad_dollar", "Broad nominal dollar index level"),
    "US.V5.BALANCE_SHEET": ("total_assets_bn", "Total assets, USD bn"),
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


def _percentile(sorted_vals: list[float], q: float) -> float | None:
    if not sorted_vals:
        return None
    pos = q * (len(sorted_vals) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def _simulate_chance(base: list[float | None], feature_fn, label_fn, observed_flips: int,
                     observed_flat: int) -> dict:
    """Shuffle the monthly changes of the feature's own history 1,000 times and re-run the
    same rule and the same hit test. Fixed seed, so two runs give the same numbers."""
    out = {"chance_rate": None, "chance_p05": None, "chance_p95": None,
           "n_flips": observed_flips, "n_flat": observed_flat,
           "chance_runs": CHANCE_RUNS, "chance_seed": CHANCE_SEED}
    idx = [i for i, v in enumerate(base) if v is not None]
    diffs = [base[b] - base[a] for a, b in zip(idx, idx[1:])]
    if len(diffs) < 4 or observed_flips == 0:
        return out
    rng = random.Random(CHANCE_SEED)
    rates = []
    for _ in range(CHANCE_RUNS):
        shuffled = diffs[:]
        rng.shuffle(shuffled)
        path = [base[idx[0]]]
        for d in shuffled:
            path.append(path[-1] + d)
        feats = [feature_fn(path, j) for j in range(len(path))]
        labs = [label_fn(feats[j]) for j in range(len(path))]
        hits = total = 0
        for j in range(1, len(labs) - HORIZON_MONTHS):
            d = labs[j] - labs[j - 1]
            if d == 0 or feats[j] is None or feats[j + HORIZON_MONTHS] is None:
                continue
            delta = feats[j + HORIZON_MONTHS] - feats[j]
            total += 1
            if delta != 0 and (delta > 0) == (d > 0):
                hits += 1
        if total:
            rates.append(hits / total)
    if not rates:
        return out
    rates.sort()
    out["chance_rate"] = round(sum(rates) / len(rates), 4)
    out["chance_p05"] = round(_percentile(rates, 0.05), 4)
    out["chance_p95"] = round(_percentile(rates, 0.95), 4)
    return out


def _infer_labels(clean: list[dict], ordmap: dict):
    """Infer the rule's two cutpoints from the observed (feature, label) pairs."""
    by = {}
    for r in clean:
        if r.get("ref") is not None:
            by.setdefault(ordmap[r["label"]], []).append(r["ref"])
    lo = (max(by[-1]) + min(by[0])) / 2.0 if -1 in by and 0 in by else None
    hi = (max(by[0]) + min(by[1])) / 2.0 if 0 in by and 1 in by else None
    if lo is None or hi is None:
        return None
    return lambda v: 0 if v is None else (1 if v >= hi else (-1 if v <= lo else 0))


def chance_rate(clean: list[dict], ordmap: dict) -> dict:
    """Chance rate from the rows alone (used by synthetic tests without a database)."""
    refs = [r.get("ref") for r in clean]
    flips = []
    for i in range(1, len(clean)):
        d = ordmap[clean[i]["label"]] - ordmap[clean[i - 1]["label"]]
        if d == 0:
            continue
        if i + HORIZON_MONTHS >= len(clean):
            break
        if refs[i] is None or refs[i + HORIZON_MONTHS] is None:
            continue
        flips.append((i, 1 if d > 0 else -1))
    n_flips = len(flips)
    n_flat = sum(1 for i, _ in flips if refs[i + HORIZON_MONTHS] - refs[i] == 0)
    label_fn = _infer_labels(clean, ordmap)
    if label_fn is None:
        return {"chance_rate": None, "chance_p05": None, "chance_p95": None,
                "n_flips": n_flips, "n_flat": n_flat,
                "chance_runs": CHANCE_RUNS, "chance_seed": CHANCE_SEED}
    return _simulate_chance(refs, lambda path, j: path[j], label_fn, n_flips, n_flat)


def _monthly_base(conn: sqlite3.Connection, series_id: str, dates: list[str],
                  from_chg3m: bool = False) -> list[float | None]:
    """Month-end level of the underlying series aligned to the state-record dates."""
    rows = conn.execute(
        "SELECT obs_date, value FROM observation WHERE series_id=? ORDER BY obs_date, published_at",
        (series_id,)).fetchall()
    by_month = {r["obs_date"][:7]: r["value"] for r in rows}
    if not from_chg3m:
        return [by_month.get(d[:7]) for d in dates]
    # The broad dollar level is an ephemeral convenience read; rebuild its scale from
    # the stored 3-month change. Scale cancels out in the percentage feature.
    chg = [by_month.get(d[:7]) for d in dates]
    base = [None] * len(chg)
    start = next((i for i in range(3, len(chg))
                  if chg[i] is not None and chg[i - 3] is not None), None)
    if start is not None:
        base[start] = 100.0
        for i in range(start + 1, len(chg)):
            if chg[i] is None or base[i - 3] is None:
                base[i] = None
            else:
                base[i] = base[i - 3] * (1.0 + chg[i] / 100.0)
    return base


def _chance_for_rule(conn: sqlite3.Connection, rule_id: str, clean: list[dict],
                     ordmap: dict, n_flips: int, n_flat: int) -> dict:
    """Use the underlying series (the feature's own history) where available, else the rows."""
    dates = [r["as_of"] for r in clean]
    if rule_id == "US.T3.POLICY_LIQUIDITY":
        base = _monthly_base(conn, "US.S4.EFFR", dates)
        feat = lambda path, j: None if j < 3 else (path[j] - path[j - 3]) * 100.0
        lab = lambda v: 0 if v is None else (1 if v >= 25 else (-1 if v <= -25 else 0))
        return _simulate_chance(base, feat, lab, n_flips, n_flat)
    if rule_id == "US.T4.EXTERNAL":
        base = _monthly_base(conn, "US.S5.DOLLAR_BROAD_CHG3M", dates, from_chg3m=True)
        feat = lambda path, j: None if j < 3 else (path[j] / path[j - 3] - 1.0) * 100.0
        lab = lambda v: 0 if v is None else (1 if v >= 1.5 else (-1 if v <= -1.5 else 0))
        return _simulate_chance(base, feat, lab, n_flips, n_flat)
    if rule_id in ("US.T5.MARKET_PRICING", "US.R1.RATES"):
        base = _monthly_base(conn, "US.S6.UST_10Y", dates)
        if rule_id == "US.T5.MARKET_PRICING":
            feat = lambda path, j: None if j < 3 else (path[j] - path[j - 3]) * 100.0
            lab = lambda v: 0 if v is None else (1 if v >= 15 else (-1 if v <= -15 else 0))
        else:
            def feat(path, j):
                if j < 120:
                    return None
                window = path[j - 120:j]
                return 100.0 * sum(1 for v in window if v <= path[j]) / len(window)
            lab = lambda v: 0 if v is None else (1 if v >= 80 else (-1 if v <= 20 else 0))
        return _simulate_chance(base, feat, lab, n_flips, n_flat)
    return chance_rate(clean, ordmap)


def summarize(rule_id: str, rows: list[dict], conn: sqlite3.Connection | None = None) -> dict:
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
        "rate": round(hits / total, 4) if total else None,
        "reference_feature": ref_label,
    }
    ch = (_chance_for_rule(conn, rule_id, clean, ordmap, total, flat)
          if conn is not None else chance_rate(clean, ordmap))
    out.update({k: ch[k] for k in ("chance_rate", "chance_p05", "chance_p95",
                                   "n_flips", "n_flat", "chance_runs", "chance_seed")})
    out["chance_caption"] = "Describes how labels behaved. It is not a forecast score."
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
    return {rule_id: summarize(rule_id, _rows_for(conn, rule_id), conn=conn) for rule_id in ORDINAL}


def compute_object(conn: sqlite3.Connection, rule_id: str = "US.R1.RATES") -> dict:
    """Benchmark report for an object rule (docs/13)."""
    return summarize(rule_id, _rows_for(conn, rule_id), conn=conn)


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
