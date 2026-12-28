"""Config-driven object export (step 7). Reads config/objects/*.toml and writes objects/<id>.json."""
from __future__ import annotations

import json
import sqlite3
import tomllib
from datetime import date
from pathlib import Path

from . import benchmarks, rules as rules_mod
from .config import CONFIG, SITE_DATA, load_series, utcnow
from .export import (
    CLOSED_NOTE, CLOSED_SERIES, MISSING_LEGS, RATE_LEGS, SOURCE_URLS,
    _latest_obs, _parent_provenance, _series_obs,
)

HORIZONS = [("1m", 21), ("3m", 63), ("6m", 126), ("12m", 252)]


def load_object_configs() -> list[dict]:
    folder = CONFIG / "objects"
    if not folder.exists():
        return []
    out = []
    for path in sorted(folder.glob("*.toml")):
        with path.open("rb") as fh:
            out.append(tomllib.load(fh))
    return out


def fmt(v, d: int = 2) -> str:
    if v is None:
        return "n/a"
    return f"{float(v):,.{d}f}".rstrip("0").rstrip(".") if d else f"{float(v):,.0f}"


def signed(v, d: int = 1) -> str:
    if v is None:
        return "n/a"
    n = float(v)
    return ("+" if n > 0 else "") + f"{n:.{d}f}"


def fmt_date(iso: str | None) -> str:
    if not iso:
        return "n/a"
    mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    y, m, d = iso[:10].split("-")
    return f"{int(d)} {mon[int(m) - 1]} {y}"


def position_text(p, window_years: int) -> str:
    if p is None:
        return "position not available"
    if p <= 0.1:
        return f"lowest in {window_years} years"
    if p >= 99.9:
        return f"highest in {window_years} years"
    return f"{fmt(p, 1)}th percentile of {window_years} years"


def short_position(p, window_years: int) -> str:
    """Compact position for the vector table. The eight lines carry the full wording."""
    if p is None:
        return "n/a"
    if p <= 0.1:
        return f"lowest {window_years}y"
    if p >= 99.9:
        return f"highest {window_years}y"
    return f"{fmt(p, 1)}th ({window_years}y)"


def word_count(text: str) -> int:
    return len(text.split())


def _pctile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    s = sorted(values)
    idx = (len(s) - 1) * q / 100
    lo, hi = int(idx), min(int(idx) + 1, len(s) - 1)
    return round(s[lo] + (s[hi] - s[lo]) * (idx - lo), 3)


def _changes(obs: list[list], sid: str, reg: dict) -> list[dict]:
    """Four equal-weight changes, in basis points for rates, in units for levels."""
    units = reg.get(sid, {}).get("units") or ""
    is_bp = reg.get(sid, {}).get("display") == "bp"
    is_level = units in ("USD million", "USD billion", "thousands", "index", "CNY per USD")
    out = []
    for lab, n in HORIZONS:
        if len(obs) > n and obs[-1][1] is not None and obs[-1 - n][1] is not None:
            d = obs[-1][1] - obs[-1 - n][1]
            if is_level:
                text = signed(d, 2) + " " + units
            elif is_bp:
                text = signed(d * 100, 1) + " bp"
            else:
                text = signed(d * 100, 1) + " bp"
            out.append({"label": lab, "text": text, "value": round(d, 4), "unit": units})
        else:
            out.append({"label": lab, "text": "n/a", "value": None, "unit": units})
    return out


def _chart_rows(obs: list[list], years: int) -> list[list]:
    if not obs:
        return []
    end = obs[-1][0]
    y = int(end[:4]) - years
    cut = f"{y}{end[4:]}"
    return [[d, v] for d, v in obs if d >= cut]


def _series_value(conn: sqlite3.Connection, sid: str, obs_cache: dict) -> float | None:
    if sid not in obs_cache:
        obs_cache[sid] = _series_obs(conn, sid)
    o = obs_cache[sid]
    return o[-1][1] if o else None


def build_values(cfg: dict, rates: dict, conn: sqlite3.Connection, obs_cache: dict) -> dict:
    """Every number available to the eight line templates, from the store only."""
    as_of = rates["as_of"]
    read = rates.get("read", {})
    ev = read.get("evidence", {})
    f = ev.get("features", {})
    dims = f.get("dimensions", {})
    ident = f.get("identities", {})
    bench = rates.get("benchmark", {})
    legs = rates.get("legs", [])
    missing = rates.get("missing_legs", [])
    flags = f.get("flags", [])
    links = cfg.get("links", [])
    window = cfg.get("percentile_window_years", 10)
    leg_by_sid = {l["series_id"]: l for l in legs}

    level = dims.get("level") or {}
    real = dims.get("real") or {}
    be = dims.get("breakeven") or {}
    tp = dims.get("term_premium") or {}
    curve = dims.get("curve") or {}
    path = dims.get("priced_path") or {}
    mom = dims.get("momentum") or {}
    cmom = dims.get("curve_momentum") or {}

    def _leg_latest(sid: str):
        l = leg_by_sid.get(sid)
        return (l or {}).get("latest_value")

    head_flags = set(cfg.get("read_change", {}).get("headline_flags", ["F1", "F2"]))
    head_texts = [x["text"] for x in flags if x["id"] in head_flags]
    active = [x for x in flags if x.get("active")]
    hit = bench.get("hit_rate", {})
    chance = bench.get("chance_rate")
    chance_text = (
        f"{fmt(chance * 100, 1)}% (5th to 95th percentile "
        f"{fmt(bench.get('chance_p05', 0) * 100, 1)} to {fmt(bench.get('chance_p95', 0) * 100, 1)}%)"
        if chance is not None else "n/a"
    )
    hit_rate = "n/a" if hit.get("rate") is None else fmt(hit["rate"] * 100, 1) + "%"
    next_dates = [f"{l['leg']} {fmt_date(l['next_release_expected'])}"
                  for l in legs if l.get("next_release_expected")][:2]
    expected_notes = list(dict.fromkeys(l["expected_note"] for l in legs if l.get("expected_note")))
    tic_date = fmt_date(leg_by_sid.get("US.S6.TIC_TOTAL", {}).get("latest_date"))
    priced_word = path.get("label") or "n/a"
    if priced_word == "Hikes":
        priced_word = "Hikes (market pricing, not a forecast)"

    return {
        "as_of": fmt_date(as_of),
        "as_of_iso": as_of,
        "data_cutoff": fmt_date(read.get("data_cutoff")),
        "data_cutoff_iso": read.get("data_cutoff"),
        "label": read.get("label") or "n/a",
        "part_count": len({l["part"] for l in legs}),
        "leg_count": len(legs),
        "leg_total": len(legs) + len(missing),
        "missing_count": len(missing),
        "stale_count": sum(1 for l in legs if l.get("stale")),
        "closed_count": sum(1 for l in legs if l.get("closed_series")),
        "provisional_count": sum(1 for l in legs if l.get("provisional")),
        "y10": fmt(level.get("value"), 2),
        "y10_pct": fmt(level.get("percentile"), 1),
        "y10_position": position_text(level.get("percentile"), window),
        "y10_word": level.get("label") or "n/a",
        "real": fmt(real.get("value"), 2),
        "real_position": position_text(real.get("percentile"), window),
        "real_word": real.get("label") or "n/a",
        "be": fmt(be.get("value"), 2),
        "be_position": position_text(be.get("percentile"), window),
        "be_word": be.get("label") or "n/a",
        "tp": fmt(tp.get("value"), 2),
        "tp_pct": fmt(tp.get("percentile"), 1),
        "tp_position": position_text(tp.get("percentile"), window),
        "tp_word": tp.get("label") or "n/a",
        "rn": fmt(_series_value(conn, "US.S6.RN_10Y", obs_cache), 2),
        "resid": fmt(ident.get("nominal_minus_real_minus_breakeven_pp"), 3),
        "resid2": fmt(ident.get("nominal_minus_rn_minus_tp_pp"), 3),
        "momentum_word": mom.get("label") or "n/a",
        "momentum_bp": signed(mom.get("chg63_bp"), 1),
        "real_bp": signed(mom.get("real_chg63_bp"), 1),
        "be_bp": signed(mom.get("breakeven_chg63_bp"), 1),
        "tp_bp": signed(mom.get("term_premium_chg63_bp"), 1),
        "curve_momentum_word": cmom.get("label") or "n/a",
        "curve_momentum_bp": signed(cmom.get("spread_2s10s_chg63_bp"), 1),
        "spread_2s10s_bp": signed(curve.get("spread_2s10s_bp"), 1),
        "spread_3m10y_bp": signed(curve.get("spread_3m10y_bp"), 1),
        "spread_5s30s_bp": signed(curve.get("spread_5s30s_bp"), 1),
        "curvature_bp": signed(curve.get("curvature_2s5s10s_bp"), 1),
        "gap_bp": signed(path.get("two_year_minus_effr_bp"), 1),
        "priced_word": priced_word,
        "fwd1y1y": fmt(path.get("fwd_1y1y"), 2),
        "fwd2y1y": fmt(path.get("fwd_2y1y"), 2),
        "fwd5y5y": fmt(path.get("fwd_5y5y"), 2),
        "be5y5y": fmt(f.get("be_5y5y"), 2),
        "link_count": len(links),
        "identity_count": sum(1 for x in links if x.get("kind") == "identity"),
        "hypothesis_count": sum(1 for x in links if x.get("kind") == "hypothesis"),
        "association_count": sum(1 for x in links if x.get("kind") == "association"),
        "flag_count": len(flags),
        "active_flag_count": len(active),
        "change_conditions": "; ".join(head_texts),
        "active_flags_text": "; ".join(x["text"] for x in active) if active else "none",
        "hit_rate_text": hit_rate,
        "hit_n": hit.get("n") if hit.get("n") is not None else "n/a",
        "chance_text": chance_text,
        "bench_months": (bench.get("sample") or {}).get("months"),
        "persistence_text": fmt((bench.get("persistence_share") or 0) * 100, 1) + "%",
        "modal_label": bench.get("modal_label") or "n/a",
        "modal_share": fmt((bench.get("modal_share") or 0) * 100, 1) + "%",
        "tic_date": tic_date,
        "next_dates": "; ".join(next_dates) if next_dates else "no scheduled release dates in the registry",
        "expected_notes": " ".join(expected_notes[:3]),
        "effr": fmt(_leg_latest("US.S4.EFFR"), 2),
        "tic_total": fmt(_leg_latest("US.S6.TIC_TOTAL"), 1),
        "h41_treasuries": fmt(_leg_latest("US.S6.H41_TREASURIES"), 0),
    }


def export_object(conn: sqlite3.Connection, cfg: dict, out_dir: Path, rates: dict | None = None) -> dict:
    """Write one objects/<id>.json from config, with the eight lines as text."""
    obj_id = cfg["id"]
    rule = rules_mod.OBJECT_RULES[0]
    rates = rates or {}
    reg = {s["id"]: s for s in load_series()}
    obs_cache: dict[str, list[list]] = {}
    values = build_values(cfg, rates, conn, obs_cache)
    window = cfg.get("window_years", 10)
    pct_window = cfg.get("percentile_window_years", 10)
    read = rates.get("read", {})
    ev = read.get("evidence", {})
    dims = ev.get("features", {}).get("dimensions", {})

    lines = []
    for line in cfg["eight_lines"]:
        need = line.get("requires", [])
        use_missing = any(values.get(k) in (None, "n/a", "") for k in need)
        text = line["missing"].format(**values) if use_missing else line["template"].format(**values)
        lines.append({
            "id": line["id"], "question": line["question"], "text": text,
            "block": line["block"], "missing_form": use_missing, "words": word_count(text),
        })

    # Dimensions table: value, position, word, four equal-size changes, as of, state.
    dimensions = []
    for d in cfg["dimensions"]:
        sid = d["series_id"]
        if sid not in obs_cache:
            obs_cache[sid] = _series_obs(conn, sid)
        obs = obs_cache[sid]
        dv = dims.get(d["word_key"], {})
        l = next((x for x in rates.get("legs", []) if x["series_id"] == sid), None)
        if d["word_key"] == "curve":
            val = signed(dv.get("spread_2s10s_bp"), 1) + " bp"
            pos = f"3m10y {signed(dv.get('spread_3m10y_bp'), 1)} bp, 5s30s {signed(dv.get('spread_5s30s_bp'), 1)} bp"
        elif d["word_key"] == "priced_path":
            val = signed(dv.get("two_year_minus_effr_bp"), 1) + " bp"
            pos = f"1y1y {fmt(dv.get('fwd_1y1y'), 2)}%, 5y5y {fmt(dv.get('fwd_5y5y'), 2)}%"
        elif d["word_key"] == "momentum":
            val = signed(dv.get("chg63_bp"), 1) + " bp / 63d"
            be_chg = dv.get("breakeven_chg63_bp")
            pos = f"real {signed(dv.get('real_chg63_bp'), 1)} bp, breakeven {signed(be_chg, 1)} bp"
        elif d["word_key"] == "curve_momentum":
            val = signed(dv.get("spread_2s10s_chg63_bp"), 1) + " bp / 63d"
            pos = "10y minus 2y"
        else:
            val = fmt(dv.get("value"), 2) + "%"
            pos = short_position(dv.get("percentile"), pct_window)
        word = dv.get("label") or "n/a"
        dimensions.append({
            "key": d["key"], "label": d["label"], "series_id": sid,
            "value": val, "position": pos, "word": word,
            "changes": _changes(obs, sid, reg),
            "as_of": (l or {}).get("latest_date"),
            "status": (l or {}).get("state", "missing"),
            "stale": bool((l or {}).get("stale")),
            "stale_reason": (l or {}).get("stale_reason"),
            "provisional": bool((l or {}).get("provisional")),
            "closed_series": bool((l or {}).get("closed_series")),
            "tip": {"label": d["label"], "plain": d["tip_plain"],
                    "how_to_read": d["tip_how"], "technical": d["tip_technical"]},
        })

    # Main chart: 10-year window, 20th and 80th percentile lines.
    main_sid = cfg["main_series"]
    if main_sid not in obs_cache:
        obs_cache[main_sid] = _series_obs(conn, main_sid)
    main_rows = _chart_rows(obs_cache[main_sid], window)
    vals = [v for _, v in main_rows if v is not None]
    main_chart = {
        "title": cfg["charts"]["main"], "series_id": main_sid, "unit": "%",
        "window_years": window, "rows": main_rows,
        "p20": _pctile(vals, 20), "p80": _pctile(vals, 80),
        "source": reg.get(main_sid, {}).get("source"),
        "period": f"{main_rows[0][0]} to {main_rows[-1][0]}" if main_rows else "n/a",
        "published": (rates.get("read") or {}).get("data_cutoff"),
        "p20_label": "20th percentile of 10 years", "p80_label": "80th percentile of 10 years",
    }

    # Cross section: yield curve, now / 3 months ago / 12 months ago.
    curve_rows = []
    for tenor, sid in zip(cfg["charts"]["curve_tenors"], cfg["charts"]["curve_sids"]):
        if sid not in obs_cache:
            obs_cache[sid] = _series_obs(conn, sid)
        o = obs_cache[sid]
        if not o:
            continue
        curve_rows.append({
            "tenor": tenor, "now": o[-1][1],
            "3m": o[-64][1] if len(o) > 63 else None,
            "12m": o[-253][1] if len(o) > 252 else None,
        })

    # Compare tabs: small series set, 5-year window.
    compare_tabs = []
    for tab in cfg["charts"]["compare_tabs"]:
        label, *sids = tab
        items = []
        for sid in sids:
            if sid not in obs_cache:
                obs_cache[sid] = _series_obs(conn, sid)
            o = obs_cache[sid]
            cut = _chart_rows(o, 2)
            if cut:
                items.append({"label": next((l["leg"] for l in rates.get("legs", [])
                                             if l["series_id"] == sid), sid),
                              "series_id": sid, "rows": cut})
        compare_tabs.append({"label": label, "items": items})

    # Composition: parts, whole, residual.
    ident_f = ev.get("features", {}).get("identities", {})
    composition = []
    for c in cfg["composition"]:
        composition.append({
            "id": c["id"], "label": c["label"], "kind": c["kind"], "note": c["note"],
            "whole": {"series_id": c["whole"],
                      "label": next((l["leg"] for l in rates.get("legs", []) if l["series_id"] == c["whole"]), c["whole"]),
                      "value": fmt(_series_value(conn, c["whole"], obs_cache), 2)},
            "parts": [{"series_id": p,
                       "label": next((l["leg"] for l in rates.get("legs", []) if l["series_id"] == p), p),
                       "value": fmt(_series_value(conn, p, obs_cache), 2)} for p in c["parts"]],
            "residual": fmt(ident_f.get(c["residual_field"]), 3),
        })

    # Links: sentence form with the current value of the other end.
    links = []
    for ln in cfg["links"]:
        other = ln["from"]
        links.append({
            "id": ln["id"], "kind": ln["kind"], "sign": ln.get("sign"),
            "lag": ln.get("lag"), "text": ln["text"], "series_id": other,
            "source": ln.get("source"),
            "other_label": next((l["leg"] for l in rates.get("legs", []) if l["series_id"] == other), other),
            "other_value": fmt(_series_value(conn, other, obs_cache), 2),
        })

    certainty = [{"label": k, "text": v.format(**values)} for k, v in cfg["certainty"].items()]
    priced_in = {"block": "priced-in", "text": cfg["priced_in"]["template"].format(**values)}
    rc = cfg["read_change"]
    flags = ev.get("features", {}).get("flags", [])
    read_change = {
        "title": rc["title"], "flags": flags,
        "active_flags": [x for x in flags if x.get("active")],
        "footer": rc["footer"].format(**values),
    }

    legs = rates.get("legs", [])
    missing_legs = rates.get("missing_legs", [])
    states = {
        "present": len(legs) + len(missing_legs),
        "legs": len(legs), "missing": len(missing_legs),
        "late": sum(1 for l in legs if l.get("stale")),
        "closed": sum(1 for l in legs if l.get("closed_series")),
        "provisional": sum(1 for l in legs if l.get("provisional")),
    }
    doc = {
        "generated_at": utcnow(),
        "id": obj_id, "place": cfg["place"], "route": cfg["route"],
        "title": cfg["title"], "definition": cfg["definition"], "question1": cfg["question1"],
        "as_of": read.get("as_of"), "data_cutoff": read.get("data_cutoff"),
        "window_years": window, "percentile_window_years": pct_window,
        "word_budget": cfg.get("word_budget", 700), "line_words_max": cfg.get("line_words_max", 25),
        "rule": rates.get("rule"), "benchmark": rates.get("benchmark"),
        "state_counts": states, "values": values,
        "eight_lines": lines, "dimensions": dimensions,
        "main_chart": main_chart, "cross_section": {"title": cfg["charts"]["cross"], "rows": curve_rows},
        "compare_tabs": [], "composition": composition, "links": links,
        "certainty": certainty, "priced_in": priced_in, "read_change": read_change,
        "legs": legs,
        "missing_legs": [
            {**m, "supply": next((g["supply"] for g in cfg.get("gaps", []) if g["leg"] == m["leg"]), None)}
            for m in missing_legs
        ],
        "part_short": cfg.get("part_short", {}),
        "auctions": [], "auction_groups": rates.get("auction_groups", []),
        "auction_note": cfg["auctions"]["note"], "auction_groups_list": cfg["auctions"]["groups"],
    }
    folder = out_dir / "objects"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{obj_id}.json"
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    detail = {"id": obj_id, "compare_tabs": compare_tabs,
              "auctions": rates.get("auctions", [])[:90]}
    detail_path = folder / f"{obj_id}.detail.json"
    detail_path.write_text(json.dumps(detail, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return {"id": obj_id, "file": str(path.relative_to(out_dir)), "bytes": path.stat().st_size,
            "detail_bytes": detail_path.stat().st_size,
            "lines": len(lines), "max_line_words": max(x["words"] for x in lines)}


# Page order from 02_PAGE_MAP section 4: the order used by homes, the board and prev/next links.
OBJECT_ORDER = [
    "US.OBJ.RATES", "US.OBJ.GROWTH", "US.OBJ.INFLATION", "US.OBJ.POLICY",
    "US.OBJ.BALANCE_SHEET", "US.OBJ.EXTERNAL", "US.OBJ.EQUITY_ENV",
    "CN.OBJ.GROWTH", "CN.OBJ.PRICES", "CN.OBJ.CREDIT", "CN.OBJ.POLICY",
    "CN.OBJ.EXTERNAL", "CN.OBJ.PROPERTY", "CN.OBJ.MARKET", "CN.OBJ.CROSSCHECK",
    "NG.OBJ.GROWTH", "NG.OBJ.PRICES", "NG.OBJ.POLICY", "NG.OBJ.EXTERNAL",
    "NG.OBJ.FISCAL", "NG.OBJ.MARKET", "NG.OBJ.BREAKS", "NG.OBJ.EQUITY_ENV",
    "GL.OBJ.OIL", "GL.OBJ.COCOA", "CR.BTC", "CR.ETH",
]


def is_live(cfg: dict) -> bool:
    return cfg.get("state") != "not_built" and "eight_lines" in cfg


def object_index() -> list[dict]:
    """All 27 object configs in page order: name, definition, place, state, step, planned legs."""
    cfgs = {c["id"]: c for c in load_object_configs()}
    ordered = [cfgs[i] for i in OBJECT_ORDER if i in cfgs]
    ordered += [c for c in cfgs.values() if c["id"] not in OBJECT_ORDER]
    out = []
    for cfg in ordered:
        live = is_live(cfg)
        out.append({
            "id": cfg["id"], "route": cfg["route"], "place": cfg["place"],
            "place_id": cfg.get("place_id"), "title": cfg["title"],
            "definition": cfg.get("definition", ""), "question1": cfg.get("question1", ""),
            "step": cfg.get("step"), "state": "live" if live else "not_built",
            "planned_legs": cfg.get("planned_legs", []),
        })
    return out


# ---------------------------------------------------------------- vector objects (step 9)

def _ann3m_rows(obs: list[list]) -> list[list]:
    """Monthly index levels to 3-month annualized rates, on the same month key as the index."""
    by_month = {d[:7]: v for d, v in obs}
    out = []
    for ym in sorted(by_month):
        total = int(ym[:4]) * 12 + int(ym[5:7]) - 1 - 3
        prev = by_month.get(f"{total // 12:04d}-{total % 12 + 1:02d}")
        a = by_month[ym]
        if prev:
            out.append([f"{ym}-01", round(((a / prev) ** 4 - 1.0) * 100.0, 4)])
    return out


def _build_legs(conn: sqlite3.Connection, as_of: str, cfg: dict, reg: dict, book, holidays: set[str]):
    """Legs and named gaps for a vector object, from the config's leg list."""
    from . import export as ex
    legs = []
    for spec in cfg.get("legs", []):
        part, label, sid = spec["part"], spec["leg"], spec["series_id"]
        meta = reg.get(sid, {})
        latest = _latest_obs(conn, sid)
        status = "missing" if latest is None else ("derived" if meta.get("policy") == "derived" else "present")
        parents = _parent_provenance(reg, sid) if status == "derived" else []
        url = SOURCE_URLS.get(meta.get("adapter"))
        if url is None and parents:
            url = next((p["source_url"] for p in parents if p["source_url"]), None)
        closed = sid in CLOSED_SERIES
        st = None
        if latest and not closed:
            st = rules_mod.series_staleness(book, sid, latest["obs_date"], as_of, reg)
        expected, expected_note = ex.expected_release(
            (st or {}).get("next_release_expected"), as_of,
            (st or {}).get("release_interval_days") or meta.get("release_interval_days"), holidays)
        if closed:
            expected, expected_note = None, None
        fnote = (latest or {}).get("footnote") or ""
        provisional = bool(latest and (
            latest.get("value_status") in ("preliminary", "provisional")
            or "preliminary" in fnote.lower() or "provisional" in fnote.lower()))
        legs.append({
            "part": part, "leg": label, "series_id": sid, "title": meta.get("title"),
            "latest_date": latest["obs_date"] if latest else None,
            "latest_value": latest["value"] if latest else None,
            "units": meta.get("units"), "display": meta.get("display"),
            "freq": meta.get("freq"), "source": meta.get("source"),
            "source_series_id": meta.get("source_series_id"), "adapter": meta.get("adapter"),
            "source_url": url, "parents": parents,
            "published_basis": latest["published_basis"] if latest else None,
            "published_at": latest["published_at"] if latest else None,
            "retrieved_at": latest["retrieved_at"] if latest else None,
            "vintage_mode": meta.get("vintage_mode") or "latest-vintage",
            "state": "closed series" if closed else ("missing" if latest is None else "live"),
            "closed_series": closed,
            "closed_note": CLOSED_NOTE if closed else None,
            "stale": bool(st and st["stale"]),
            "stale_reason": (st or {}).get("stale_reason"),
            "age_days": (st or {}).get("age_days"),
            "stale_after_days": (st or {}).get("stale_after_days"),
            "next_release_expected": expected,
            "expected_note": expected_note,
            "provisional": provisional,
            "revision_class": meta.get("revision_class"), "status": status, "note": meta.get("note", ""),
            "break_marker": meta.get("breaks"),
        })
    missing_legs = [{"part": m["part"], "leg": m["leg"], "reason": m["reason"],
                     "supply": m.get("supply")} for m in cfg.get("missing_legs", [])]
    return legs, missing_legs


def _rank(v) -> str:
    if v is None:
        return "n/a"
    n = int(round(v))
    if 10 <= n % 100 <= 20:
        suf = "th"
    else:
        suf = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"


def build_vector_values(cfg: dict, r, ev: dict, bench: dict, legs: list, missing_legs: list,
                        features: dict) -> dict:
    """Every number and phrase the vector object's templates can use."""
    flags = features.get("flags") or []
    head_flags = set(cfg.get("read_change", {}).get("headline_flags", []))
    head_texts = [x["text"] for x in flags if x["id"] in head_flags]
    active = [x for x in flags if x.get("active")]
    hit = bench.get("hit_rate") or {}
    chance = bench.get("chance_rate")
    chance_text = (
        f"{fmt(chance * 100, 1)}% (5th to 95th percentile "
        f"{fmt(bench.get('chance_p05', 0) * 100, 1)} to {fmt(bench.get('chance_p95', 0) * 100, 1)}%)"
        if chance is not None else "n/a"
    )
    hit_rate = "n/a" if hit.get("rate") is None else fmt(hit["rate"] * 100, 1) + "%"
    next_dates = [f"{l['leg']} {fmt_date(l['next_release_expected'])}"
                  for l in legs if l.get("next_release_expected")][:2]
    expected_notes = list(dict.fromkeys(l["expected_note"] for l in legs if l.get("expected_note")))
    values = {
        "as_of": fmt_date(r["as_of"]), "as_of_iso": r["as_of"],
        "data_cutoff": fmt_date(r["data_cutoff"]), "data_cutoff_iso": r["data_cutoff"],
        "label": r["label"],
        "part_count": len({l["part"] for l in legs}),
        "leg_count": len(legs), "leg_total": len(legs) + len(missing_legs),
        "missing_count": len(missing_legs),
        "stale_count": sum(1 for l in legs if l.get("stale")),
        "closed_count": sum(1 for l in legs if l.get("closed_series")),
        "provisional_count": sum(1 for l in legs if l.get("provisional")),
        "link_count": len(cfg.get("links", [])),
        "identity_count": sum(1 for x in cfg.get("links", []) if x.get("kind") == "identity"),
        "hypothesis_count": sum(1 for x in cfg.get("links", []) if x.get("kind") == "hypothesis"),
        "association_count": sum(1 for x in cfg.get("links", []) if x.get("kind") == "association"),
        "flag_count": len(flags), "active_flag_count": len(active),
        "change_conditions": "; ".join(head_texts),
        "active_flags_text": "; ".join(x["text"] for x in active) if active else "none",
        "hit_rate_text": hit_rate,
        "hit_n": hit.get("n") if hit.get("n") is not None else "n/a",
        "chance_text": chance_text,
        "bench_months": (bench.get("sample") or {}).get("months"),
        "persistence_text": fmt((bench.get("persistence_share") or 0) * 100, 1) + "%",
        "modal_label": bench.get("modal_label") or "n/a",
        "modal_share": fmt((bench.get("modal_share") or 0) * 100, 1) + "%",
        "next_dates": "; ".join(next_dates) if next_dates else "no scheduled release dates in the registry",
        "expected_notes": " ".join(expected_notes[:3]),
    }
    for k, v in (features.get("scalars") or {}).items():
        values[k] = v if isinstance(v, str) else fmt(v, 2)
    dims = features.get("dimensions") or {}
    for d in cfg.get("dimensions", []):
        dv = dims.get(d["word_key"]) or {}
        key = d["key"]
        values[key] = dv.get("value_text") or "n/a"
        values[key + "_position"] = dv.get("position_text") or "n/a"
        values[key + "_word"] = dv.get("label") or "n/a"
        values[key + "_pct"] = _rank(dv.get("percentile"))
        asof = dv.get("as_of")
        if asof and len(asof) == 7:
            asof += "-01"
        values[key + "_date"] = fmt_date(asof)
    return values


def export_vector_object(conn: sqlite3.Connection, cfg: dict, out_dir: Path, r, rule: dict,
                         reg: dict, book, holidays: set[str]) -> dict:
    """Write one objects/<id>.json for a vector rule object (inflation, policy, growth)."""
    obj_id = cfg["id"]
    ev = json.loads(r["evidence"]) if isinstance(r["evidence"], str) else (r["evidence"] or {})
    features = ev.get("features") or {}
    bench = benchmarks.compute_object(conn, cfg["rule_id"])
    legs, missing_legs = _build_legs(conn, r["as_of"], cfg, reg, book, holidays)
    values = build_vector_values(cfg, r, ev, bench, legs, missing_legs, features)
    rev = rules_mod.revision_summary(conn, r["as_of"])["public"]
    values["revision_note"] = rev["label"] if cfg["id"] in ("US.OBJ.INFLATION", "US.OBJ.GROWTH") else ""
    values["revision_detail"] = rev["detail"] if cfg["id"] in ("US.OBJ.INFLATION", "US.OBJ.GROWTH") else ""
    window = cfg.get("window_years", 10)
    pct_window = cfg.get("percentile_window_years", 10)

    lines = []
    for line in cfg["eight_lines"]:
        need = line.get("requires", [])
        use_missing = any(values.get(k) in (None, "n/a", "") for k in need)
        text = line["missing"].format(**values) if use_missing else line["template"].format(**values)
        lines.append({
            "id": line["id"], "question": line["question"], "text": text,
            "block": line["block"], "missing_form": use_missing, "words": word_count(text),
        })

    dims = features.get("dimensions") or {}
    dimensions = []
    for d in cfg["dimensions"]:
        sid = d["series_id"]
        dv = dims.get(d["word_key"]) or {}
        leg = next((x for x in legs if x["series_id"] == sid), None)
        asof = dv.get("as_of")
        if asof and len(asof) == 7:
            asof += "-01"
        if not asof and leg:
            asof = leg.get("latest_date")
        dimensions.append({
            "key": d["key"], "label": d["label"], "series_id": sid,
            "value": dv.get("value_text") or "n/a",
            "position": dv.get("position_text") or "n/a",
            "word": dv.get("label") or "n/a",
            "changes": dv.get("changes") or [],
            "as_of": asof,
            "status": (leg or {}).get("state", "missing"),
            "stale": bool((leg or {}).get("stale")),
            "stale_reason": (leg or {}).get("stale_reason"),
            "provisional": bool((leg or {}).get("provisional")),
            "closed_series": bool((leg or {}).get("closed_series")),
            "tip": {"label": d["label"], "plain": d["tip_plain"],
                    "how_to_read": d["tip_how"], "technical": d["tip_technical"]},
        })

    main_sid = cfg["main_series"]
    obs_cache: dict[str, list[list]] = {}
    obs_cache[main_sid] = _series_obs(conn, main_sid)
    main_mode = cfg["charts"].get("main_mode")
    if main_mode == "ann3m":
        main_rows = _chart_rows(_ann3m_rows(obs_cache[main_sid]), window)
    else:
        main_rows = _chart_rows(obs_cache[main_sid], window)
    vals = [v for _, v in main_rows if v is not None]
    main_chart = {
        "title": cfg["charts"]["main"], "series_id": main_sid, "unit": cfg["charts"].get("main_unit", "%"),
        "window_years": window, "rows": main_rows,
        "p20": _pctile(vals, 20), "p80": _pctile(vals, 80),
        "source": reg.get(main_sid, {}).get("source"),
        "period": f"{main_rows[0][0]} to {main_rows[-1][0]}" if main_rows else "n/a",
        "published": r["data_cutoff"],
        "p20_label": "20th percentile of 10 years", "p80_label": "80th percentile of 10 years",
    }

    if features.get("cross_rows"):
        cross_rows = features["cross_rows"]
    else:
        cross_rows = []
        for tenor, sid in zip(cfg["charts"].get("curve_tenors", []), cfg["charts"].get("curve_sids", [])):
            o = obs_cache.setdefault(sid, _series_obs(conn, sid))
            if not o:
                continue
            cross_rows.append({"tenor": tenor, "now": o[-1][1],
                               "3m": o[-64][1] if len(o) > 63 else None,
                               "12m": o[-253][1] if len(o) > 252 else None})
    cross_section = {"title": cfg["charts"]["cross"], "rows": cross_rows,
                     "row_head": cfg["charts"].get("cross_row_head", "Tenor"),
                     "svg": cfg["charts"].get("cross_svg", True),
                     "aria": cfg["charts"].get("cross_aria", "Treasury curve now, percent")}

    compare_tabs = []
    for tab in cfg["charts"].get("compare_tabs", []):
        label, *sids = tab
        items = []
        for sid in sids:
            o = obs_cache.setdefault(sid, _series_obs(conn, sid))
            cut = _chart_rows(o, 2)
            if cut:
                items.append({"label": next((l["leg"] for l in legs if l["series_id"] == sid), sid),
                              "series_id": sid, "rows": cut})
        compare_tabs.append({"label": label, "items": items})

    ident_f = features.get("identities") or {}
    composition = []
    for c in cfg.get("composition", []):
        if c.get("kind") == "note":
            composition.append({"id": c["id"], "label": c["label"], "kind": "note", "note": c["note"],
                                "whole": None, "parts": [], "residual": None})
            continue
        composition.append({
            "id": c["id"], "label": c["label"], "kind": c["kind"], "note": c["note"],
            "whole": {"series_id": c["whole"],
                      "label": next((l["leg"] for l in legs if l["series_id"] == c["whole"]), c["whole"]),
                      "value": fmt(_series_value(conn, c["whole"], obs_cache), 2)},
            "parts": [{"series_id": p,
                       "label": next((l["leg"] for l in legs if l["series_id"] == p), p),
                       "value": fmt(_series_value(conn, p, obs_cache), 2)} for p in c["parts"]],
            "residual": fmt(ident_f.get(c["residual_field"]), 3),
        })

    links = []
    for ln in cfg.get("links", []):
        other = ln["from"]
        if ln.get("other_text") is not None:
            other_value = ln["other_text"]
        else:
            other_value = fmt(_series_value(conn, other, obs_cache), 2)
        links.append({
            "id": ln["id"], "kind": ln["kind"], "sign": ln.get("sign"),
            "lag": ln.get("lag"), "text": ln["text"], "series_id": other,
            "source": ln.get("source"),
            "other_label": ln.get("other_label") or next((l["leg"] for l in legs if l["series_id"] == other), other),
            "other_value": other_value,
            "other_unit": ln.get("unit", "%"),
        })

    certainty = [{"label": k, "text": v.format(**values)} for k, v in cfg["certainty"].items()]
    priced_in = {"block": "priced-in", "text": cfg["priced_in"]["template"].format(**values)}
    rc = cfg["read_change"]
    flags = features.get("flags") or []
    read_change = {
        "title": rc["title"], "flags": flags,
        "active_flags": [x for x in flags if x.get("active")],
        "footer": rc["footer"].format(**values),
    }

    states = {
        "present": len(legs) + len(missing_legs),
        "legs": len(legs), "missing": len(missing_legs),
        "late": sum(1 for l in legs if l.get("stale")),
        "closed": sum(1 for l in legs if l.get("closed_series")),
        "provisional": sum(1 for l in legs if l.get("provisional")),
    }
    doc = {
        "generated_at": utcnow(),
        "id": obj_id, "place": cfg["place"], "route": cfg["route"],
        "title": cfg["title"], "definition": cfg["definition"], "question1": cfg["question1"],
        "as_of": r["as_of"], "data_cutoff": r["data_cutoff"],
        "window_years": window, "percentile_window_years": pct_window,
        "word_budget": cfg.get("word_budget", 700), "line_words_max": cfg.get("line_words_max", 25),
        "trial_id": cfg.get("trial_id"),
        "rule": {"id": cfg["rule_id"], "version": r["rule_version"], "title": rule["title"],
                 "text": rule["text"], "inputs": rule["inputs"], "sha256": rules_mod.rule_hash(rule)},
        "benchmark": bench,
        "state_counts": states, "values": values,
        "eight_lines": lines, "dimensions": dimensions,
        "main_chart": main_chart, "cross_section": cross_section,
        "compare_tabs": [], "composition": composition, "links": links,
        "certainty": certainty, "priced_in": priced_in, "read_change": read_change,
        "revisions": rev,
        "legs": legs, "missing_legs": missing_legs,
        "part_short": cfg.get("part_short", {}),
        "auctions": [], "auction_groups": [],
        "auction_note": "", "auction_groups_list": [],
    }
    folder = out_dir / "objects"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{obj_id}.json"
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    detail = {"id": obj_id, "compare_tabs": compare_tabs, "auctions": []}
    detail_path = folder / f"{obj_id}.detail.json"
    detail_path.write_text(json.dumps(detail, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return {"id": obj_id, "file": str(path.relative_to(out_dir)), "bytes": path.stat().st_size,
            "detail_bytes": detail_path.stat().st_size,
            "lines": len(lines), "max_line_words": max(x["words"] for x in lines)}


def export_objects(conn: sqlite3.Connection, out_dir: Path = SITE_DATA, rates: dict | None = None) -> list[dict]:
    if rates is None or not isinstance(rates.get("legs"), list):
        rates = json.loads((out_dir / "rates.json").read_text(encoding="utf-8"))
    index = object_index()
    reg = {s["id"]: s for s in load_series()}
    book = rules_mod.Book(conn)
    from .export import load_holidays
    holidays = load_holidays()
    rules_by_id = {x["id"]: x for x in rules_mod.OBJECT_RULES}
    out = []
    for cfg in load_object_configs():
        if not is_live(cfg):
            continue
        if cfg.get("rule_id") == "US.R1.RATES":
            out.append(export_object(conn, cfg, out_dir, rates))
            continue
        rule = rules_by_id.get(cfg.get("rule_id"))
        if not rule:
            continue
        r = conn.execute(
            "SELECT * FROM v_state_current WHERE rule_id=? ORDER BY as_of DESC LIMIT 1",
            (cfg["rule_id"],)).fetchone()
        if not r:
            continue
        out.append(export_vector_object(conn, cfg, out_dir, r, rule, reg, book, holidays))
    folder = out_dir / "objects"
    folder.mkdir(parents=True, exist_ok=True)
    # Attach the shared map block to every live object export.
    from .library import load_object_maps
    maps = load_object_maps()
    for doc in out:
        m = maps.get(doc["id"])
        if not m:
            continue
        path = folder / f"{doc['id']}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["map"] = {k: m[k] for k in ("id", "route", "title", "map_title", "layout",
                                             "columns", "anchor", "links", "not_drawn", "kept_off", "loop")}
        payload["engines"] = m["engines"]
        payload["lights"] = m["lights"]
        path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (folder / "index.json").write_text(json.dumps({"objects": index}, ensure_ascii=False, separators=(",", ":")),
                                       encoding="utf-8")
    # Small map for live object routes so they do not load the full index on first screen.
    live_map = {
        o["id"]: {k: o[k] for k in ("id", "route", "place", "place_id", "title", "definition", "state")}
        for o in index if o["state"] == "live"
    }
    (folder / "live.json").write_text(json.dumps(live_map, ensure_ascii=False, separators=(",", ":")),
                                      encoding="utf-8")
    return out
