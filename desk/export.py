"""Export the public JSON the site reads. Derived state only for non-redistributable series."""
from __future__ import annotations

import json
import sqlite3
import tomllib
from datetime import date, timedelta

from . import benchmarks, engines as engines_mod, graph, rules as rules_mod
from .config import CONFIG, SITE_DATA, load_glossary, load_series, utcnow

MONTH = ["January", "February", "March", "April", "May", "June", "July", "August",
         "September", "October", "November", "December"]
from .rules import PAIRS, RULES, RULE_VERSION, rule_hash

# Rate complex leg map (docs/13 section 2). (part, label, series_id)
RATE_LEGS = [
    ("Policy rate and path", "Effective fed funds rate", "US.S4.EFFR"),
    ("Policy rate and path", "1y1y forward (par, approx)", "US.S6.FWD_1Y1Y"),
    ("Policy rate and path", "2y1y forward (par, approx)", "US.S6.FWD_2Y1Y"),
    ("Policy rate and path", "5y5y forward (par, approx)", "US.S6.FWD_5Y5Y"),
    ("Bill and front end", "3m bill", "US.S6.UST_3M"),
    ("Bill and front end", "6m bill", "US.S6.UST_6M"),
    ("Bill and front end", "1y", "US.S6.UST_1Y"),
    ("Curve", "2y", "US.S6.UST_2Y"),
    ("Curve", "3y", "US.S6.UST_3Y"),
    ("Curve", "5y", "US.S6.UST_5Y"),
    ("Curve", "7y", "US.S6.UST_7Y"),
    ("Curve", "10y", "US.S6.UST_10Y"),
    ("Curve", "20y", "US.S6.UST_20Y"),
    ("Curve", "30y", "US.S6.UST_30Y"),
    ("Real yields", "5y real", "US.S6.UST_5Y_REAL"),
    ("Real yields", "10y real", "US.S6.UST_10Y_REAL"),
    ("Real yields", "20y real", "US.S6.UST_20Y_REAL"),
    ("Real yields", "30y real", "US.S6.UST_30Y_REAL"),
    ("Breakevens", "5y breakeven", "US.S6.BREAKEVEN_5Y"),
    ("Breakevens", "10y breakeven", "US.S6.BREAKEVEN_10Y"),
    ("Breakevens", "20y breakeven", "US.S6.BREAKEVEN_20Y"),
    ("Breakevens", "30y breakeven", "US.S6.BREAKEVEN_30Y"),
    ("Breakevens", "5y5y forward breakeven", "US.S6.BE_5Y5Y"),
    ("Term premium and risk-neutral", "2y term premium (ACM)", "US.S6.TERM_PREM_2Y"),
    ("Term premium and risk-neutral", "5y term premium (ACM)", "US.S6.TERM_PREM_5Y"),
    ("Term premium and risk-neutral", "10y term premium (ACM)", "US.S6.TERM_PREM_10Y"),
    ("Term premium and risk-neutral", "2y risk-neutral yield (ACM)", "US.S6.RN_2Y"),
    ("Term premium and risk-neutral", "5y risk-neutral yield (ACM)", "US.S6.RN_5Y"),
    ("Term premium and risk-neutral", "10y risk-neutral yield (ACM)", "US.S6.RN_10Y"),
    ("Spreads and curvature", "2s10s", "US.S6.SPREAD_2S10S"),
    ("Spreads and curvature", "3m10y", "US.S6.SPREAD_3M10Y"),
    ("Spreads and curvature", "5s30s", "US.S6.SPREAD_5S30S"),
    ("Spreads and curvature", "2s5s10s curvature", "US.S6.CURV_2S5S10S"),
    ("Cross-checks", "Broad dollar, 3m change", "US.S5.DOLLAR_BROAD_CHG3M"),
    ("Cross-checks", "Broad dollar, 10y percentile", "US.S5.DOLLAR_BROAD_PCT"),
    ("Supply and demand", "Foreign holdings of Treasuries (TIC)", "US.S6.TIC_TOTAL"),
    ("Supply and demand", "Foreign official holdings (TIC)", "US.S6.TIC_OFFICIAL"),
    ("Supply and demand", "Foreign holdings, older basis (pre-2020)", "US.S6.TIC_OLD_BASIS"),
    ("Supply and demand", "Fed holdings of Treasuries outright", "US.S6.H41_TREASURIES"),
]

# Legs that exist in the object but have no stored series yet (docs/13 section 2).
# Step 4 closes the foreign holdings and Fed holdings gaps with TIC and H.4.1 legs.
MISSING_LEGS = [
    ("Cross-checks", "Credit spreads",
     "ICE BofA option-adjusted spreads are licensed and hosted on FRED as a convenience read only. Not stored under the licence policy. Shown as a gap, not proxied."),
]

# Sources that have ended on purpose. A closed series is never "late" (03 section 6).
CLOSED_SERIES = {"US.S6.TIC_OLD_BASIS"}
CLOSED_NOTE = ("Closed series, ends December 2019. Replaced by the live TIC SLT/BL-2 basis "
               "from January 2020; never joined.")


def load_holidays() -> set[str]:
    """US release holidays from config/holidays.toml."""
    path = CONFIG / "holidays.toml"
    if not path.exists():
        return set()
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return {h["date"] for h in data.get("holiday", [])}


def expected_release(raw: str | None, as_of: str, interval_days: int | None,
                     holidays: set[str]) -> tuple[str | None, str | None]:
    """Expected release date that skips weekends and holidays and never lies in the past."""
    if not raw:
        return None, None
    try:
        d = date.fromisoformat(raw[:10])
        asof = date.fromisoformat(as_of[:10])
    except ValueError:
        return None, None
    note = None
    if d <= asof:
        note = f"Expected {d.day} {MONTH[d.month - 1]}. Not seen yet."
        step = max(1, int(interval_days or 1))
        d = asof + timedelta(days=step)
        while d <= asof:
            d += timedelta(days=step)
    while d.weekday() >= 5 or d.isoformat() in holidays:
        d += timedelta(days=1)
    return d.isoformat(), note


SOURCE_URLS = {
    "treasury_nominal": "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve",
    "treasury_real": "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_real_yield_curve",
    "acm": "https://www.newyorkfed.org/research/data_indicators/term-premia-tabs",
    "nyfed_effr": "https://www.newyorkfed.org/markets/reference-rates/effr",
    "fred_csv": "https://fred.stlouisfed.org/series/DTWEXBGS",
    "auctions": "https://fiscaldata.treasury.gov/datasets/treasury-securities-auctions-data/",
    "fed_h41": "https://www.federalreserve.gov/releases/h41/current/h41.htm",
    "fed_h10": "https://www.federalreserve.gov/releases/h10/current/",
    "dol_claims": "https://www.dol.gov/ui/data.pdf",
    "tic_slt5": "https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table5.html",
    "tic_slt3": "https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table3.html",
    "tic_mfhhis01": "https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/mfhhis01.txt",
    "bls": "https://www.bls.gov/",
    "bls_flat": "https://download.bls.gov/pub/time.series/",
    "bea_gdp": "https://apps.bea.gov/iTable/?ReqID=19&step=2&isuri=1&categories=survey",
    "bea_pce": "https://apps.bea.gov/iTable/?ReqID=19&step=2&isuri=1&categories=survey",
    "bea_pce_headline": "https://apps.bea.gov/iTable/?ReqID=19&step=2&isuri=1&categories=survey",
    "nyfed_onrrp": "https://www.newyorkfed.org/markets/desk-operations/reverse-repo",
    "dts_tga": "https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/",
}


def _series_obs(conn, series_id, since=None):
    if since is None:
        since = "2000-01-01" if series_id in ("US.S6.TIC_OLD_BASIS", "US.S4.NET_LIQ") else "2016-01-01"
    q = """SELECT obs_date, value, origin, value_status FROM observation o
           WHERE series_id=? AND obs_date >= ? AND published_at = (
             SELECT MAX(published_at) FROM observation o2
             WHERE o2.series_id=o.series_id AND o2.obs_date=o.obs_date)
           ORDER BY obs_date"""
    return [[r["obs_date"], r["value"]] for r in conn.execute(q, (series_id, since))]


def _latest_state(conn, rule_id):
    r = conn.execute(
        "SELECT * FROM v_state_current WHERE rule_id=? ORDER BY as_of DESC LIMIT 1",
        (rule_id,)
    ).fetchone()
    return r


def _latest_obs(conn, series_id):
    r = conn.execute(
        """SELECT obs_date, value, value_status, footnote, published_at, published_basis, retrieved_at
           FROM observation WHERE series_id=?
           ORDER BY obs_date DESC, published_at DESC LIMIT 1""", (series_id,)).fetchone()
    return dict(r) if r else None


def _parent_provenance(reg: dict, sid: str, seen=None):
    """For a derived leg: the derived leg, its parents, then each parent's source URL."""
    seen = set(seen or ())
    if sid in seen:
        return []
    seen.add(sid)
    out = []
    for pid in reg.get(sid, {}).get("parents", []):
        pm = reg.get(pid, {})
        url = SOURCE_URLS.get(pm.get("adapter"))
        if not url and pm.get("parents"):
            up = _parent_provenance(reg, pid, seen)
            url = next((p["source_url"] for p in up if p["source_url"]), None)
        out.append({
            "series_id": pid,
            "leg": pm.get("title") or pid.replace("US.S6.", ""),
            "source": pm.get("source"),
            "source_series_id": pm.get("source_series_id"),
            "source_url": url,
            "adapter": pm.get("adapter"),
        })
    return out


def build_rates(conn, out_dir) -> dict:
    """Write rates.json: the US rate complex object read, legs, missing legs, auctions, benchmark."""
    rule = rules_mod.OBJECT_RULES[0]
    rid = rule["id"]
    reg = {s["id"]: s for s in load_series()}
    r = conn.execute("SELECT * FROM v_state_current WHERE rule_id=? ORDER BY as_of DESC LIMIT 1", (rid,)).fetchone()
    if not r:
        return {}
    ev = json.loads(r["evidence"])
    hist = [{"as_of": x["as_of"], "label": x["label"]}
            for x in conn.execute(
                "SELECT as_of, label FROM v_state_current WHERE rule_id=? AND rule_version=? ORDER BY as_of",
                (rid, r["rule_version"]))]
    auctions = [dict(x) for x in conn.execute(
        """SELECT auction_date, security_type, security_term, high_yield, bid_to_cover, offering_amt,
                  total_accepted, dealer_share, indirect_share, reopening, source_url,
                  is_inflation_protected, is_floating, auction_group
           FROM auction ORDER BY auction_date DESC, security_term LIMIT 120""")]
    # Averages are computed inside one group only. Nominal, inflation-protected and floating
    # issues are never averaged together (TEST-US-AUCTION-TYPE).
    auction_groups = {}
    for a in auctions:
        g = a.get("auction_group") or "Nominal"
        slot = auction_groups.setdefault(g, {"group": g, "count": 0, "high_yield_mean": None,
                                             "bid_to_cover_mean": None, "dealer_share_mean": None,
                                             "indirect_share_mean": None})
        slot["count"] += 1
        for field in ("high_yield", "bid_to_cover", "dealer_share", "indirect_share"):
            vals = [x[field] for x in auctions if (x.get("auction_group") or "Nominal") == g
                    and x.get(field) is not None]
            slot[field + "_mean"] = round(sum(vals) / len(vals), 4) if vals else None
    book = rules_mod.Book(conn)
    holidays = load_holidays()
    legs = []
    for part, label, sid in RATE_LEGS:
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
            st = rules_mod.series_staleness(book, sid, latest["obs_date"], r["as_of"], reg)
        expected, expected_note = expected_release(
            (st or {}).get("next_release_expected"), r["as_of"],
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
    legs.append({
        "part": "Supply and demand", "leg": "Treasury auctions (2y, 10y, 30y)", "series_id": "US.RC.AUCTIONS",
        "title": "Auction results: bid-to-cover, dealer and indirect shares",
        "latest_date": auctions[0]["auction_date"] if auctions else None, "latest_value": None,
        "units": "ratio / share", "freq": "event", "source": "US Treasury FiscalData",
        "source_series_id": "auctions_query", "adapter": "auctions",
        "source_url": SOURCE_URLS["auctions"], "parents": [],
        "published_basis": "calendar", "published_at": None, "retrieved_at": None,
        "vintage_mode": "latest-vintage",
        "stale": False, "stale_reason": None, "age_days": None, "stale_after_days": None,
        "next_release_expected": None, "provisional": False,
        "revision_class": "never",
        "status": "present" if auctions else "missing",
        "note": "Auction results as published. High yield is shown as published and is not used in any score.",
        "break_marker": None,
    })
    doc = {
        "generated_at": utcnow(), "as_of": r["as_of"],
        "rule": {"id": rid, "version": r["rule_version"], "title": rule["title"], "text": rule["text"],
                 "inputs": rule["inputs"], "sha256": rule_hash(rule)},
        "read": {"label": r["label"], "sublabel": ev.get("sublabel"), "as_of": r["as_of"],
                 "data_cutoff": r["data_cutoff"], "computed_at": r["computed_at"],
                 "evidence": ev, "history": hist},
        "benchmark": benchmarks.compute_object(conn, rid),
        "legs": legs,
        "missing_legs": [{"part": p, "leg": l, "reason": why} for p, l, why in MISSING_LEGS],
        "auctions": auctions,
        "auction_groups": [auction_groups[g] for g in ("Nominal", "Inflation-protected", "Floating")
                           if g in auction_groups],
    }
    (out_dir / "rates.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"as_of": r["as_of"], "legs": len(legs), "auctions": len(auctions)}


PLACES = [
    {"id": "us", "name": "United States", "route": "#/us"},
    {"id": "cn", "name": "China", "route": "#/cn"},
    {"id": "ng", "name": "Nigeria", "route": "#/ng"},
]

BOARD_COLUMNS = [
    {"id": "growth_slack", "label": "Growth and slack"},
    {"id": "inflation", "label": "Inflation"},
    {"id": "policy_liquidity", "label": "Policy and liquidity"},
    {"id": "external", "label": "External"},
    {"id": "market_pricing", "label": "Market pricing"},
]

CELL_ROUTES = {
    "us": {"growth_slack": "#/us/growth", "inflation": "#/us/inflation",
           "policy_liquidity": "#/us/policy", "external": "#/us/external",
           "market_pricing": "#/us/rates"},
    "cn": {"growth_slack": "#/cn/growth", "inflation": "#/cn/prices",
           "policy_liquidity": "#/cn/policy", "external": "#/cn/external",
           "market_pricing": "#/cn/market"},
    "ng": {"growth_slack": "#/ng/growth", "inflation": "#/ng/prices",
           "policy_liquidity": "#/ng/policy", "external": "#/ng/external",
           "market_pricing": "#/ng/market"},
}

BOARD_STRIP = [
    {"id": "oil", "name": "Oil", "route": "#/global/oil", "object_id": "GL.OBJ.OIL"},
    {"id": "cocoa", "name": "Cocoa", "route": "#/global/cocoa", "object_id": "GL.OBJ.COCOA"},
    {"id": "btc", "name": "BTC", "route": "#/global/btc", "object_id": "CR.BTC"},
    {"id": "eth", "name": "ETH", "route": "#/global/eth", "object_id": "CR.ETH"},
]

# Objects with no tile on the board (02_PAGE_MAP section 3.3).
BOARD_OTHER_OBJECTS = [
    "US.OBJ.RATES", "US.OBJ.BALANCE_SHEET", "US.OBJ.EQUITY_ENV",
    "CN.OBJ.PROPERTY", "CN.OBJ.CROSSCHECK",
    "NG.OBJ.FISCAL", "NG.OBJ.BREAKS", "NG.OBJ.EQUITY_ENV",
]

SERIES_OBJECT = [
    ("US.S1.", "US.OBJ.GROWTH"), ("US.S2.", "US.OBJ.GROWTH"),
    ("US.S3.", "US.OBJ.INFLATION"), ("US.S4.", "US.OBJ.POLICY"),
    ("US.S5.", "US.OBJ.EXTERNAL"), ("US.S6.", "US.OBJ.RATES"),
]

BOARD_NOTE = "The words come from a separate rule for each place. Open a cell to see its scale."


def _since(history: list[dict]) -> str | None:
    """Month the current word began. A stale blip does not restart the run."""
    if not history:
        return None
    cur = history[-1]["label"]
    start = history[-1]["as_of"]
    for row in reversed(history[:-1]):
        if row["label"] == cur:
            start = row["as_of"]
        elif row["label"] == "stale":
            continue
        else:
            break
    y, m = int(start[:4]), int(start[5:7])
    return f"since {MONTH[m - 1][:3]} {y}"


def _tile_cell(tile: dict, col: str) -> dict:
    """One US board cell: the word, the one input a reader would recognise, since, badges."""
    ev = tile.get("evidence") or {}
    feats = ev.get("features") or {}
    inputs = ev.get("inputs") or []

    def feat(sid: str, key: str):
        for i in inputs:
            if i["series_id"] == sid and i.get("feature") and key in i["feature"]:
                return i["feature"][key]
        return None

    if col == "growth_slack":
        v = feat("US.S1.PAYROLLS", "three_month_avg_change_k")
        label, value = "payrolls", (f"{v:+.0f}k avg" if v is not None else "n/a")
    elif col == "inflation":
        v = feat("US.S3.CPI_CORE", "ann3m")
        label, value = "core CPI", (f"{v:.2f}% ann." if v is not None else "n/a")
    elif col == "policy_liquidity":
        v = feat("US.S4.EFFR", "chg3m_bp")
        label, value = "policy rate", (f"{v:+.0f} bp" if v is not None else "n/a")
    elif col == "external":
        v = feat("US.S5.DOLLAR_BROAD_CHG3M", "chg3m_pct")
        if v is None:
            v = feat("US.S5.DOLLAR_BROAD", "chg3m_pct")
        label, value = "dollar", (f"{v:+.1f}%" if v is not None else "n/a")
    else:
        v = feat("US.S6.UST_10Y", "chg63_bp")
        label, value = "10-year yield", (f"{v:+.0f} bp" if v is not None else "n/a")
    late = [i for i in ((ev.get("ragged_edge") or {}).get("inputs") or []) if i.get("stale")]
    badges = []
    if late:
        badges.append({"kind": "late", "text": "late"})
    win = feats.get("net_liquidity_window_years")
    if win is not None and win < 10:
        badges.append({"kind": "short", "text": f"{win}-year window"})
    word2 = tile.get("sublabel")
    if word2 in ("None", "n/a", ""):
        word2 = None
    return {
        "column": col, "state": "live", "route": CELL_ROUTES["us"][col],
        "word": tile["label"], "word2": word2,
        "input": label, "value": value, "horizon": "3m",
        "since": _since(tile.get("history") or []),
        "badges": badges,
        "stale_inputs": [i["series_id"] for i in late],
    }


def _object_for_series(sid: str) -> str | None:
    for prefix, oid in SERIES_OBJECT:
        if sid.startswith(prefix):
            return oid
    return None


def _fmt_release_value(v, units: str | None) -> str:
    if v is None:
        return "n/a"
    if units == "percent":
        return f"{float(v):.2f}%"
    if units == "index":
        return f"{float(v):.2f} index"
    if units == "thousands":
        return f"{float(v):,.0f}k"
    return f"{float(v):,.2f}"


def _came_out(out_dir, as_of: str, reg_by_id: dict, idx_by_id: dict) -> list[dict]:
    """Non-daily releases in the last seven days, in date order, never ranked."""
    path = out_dir / "releases.json"
    if not path.exists() or not as_of:
        return []
    try:
        rows = json.loads(path.read_text(encoding="utf-8")).get("rows", [])
    except (OSError, ValueError):
        return []
    start = (date.fromisoformat(as_of) - timedelta(days=7)).isoformat()
    seen = set()
    out = []
    for r in sorted(rows, key=lambda x: (x.get("release_date") or "", x.get("series_id") or ""), reverse=True):
        d = r.get("release_date") or ""
        if not (start <= d <= as_of):
            continue
        sid = r.get("series_id")
        meta = reg_by_id.get(sid, {})
        if meta.get("freq") == "D" or sid in seen:
            continue
        oid = _object_for_series(sid)
        obj = idx_by_id.get(oid or "", {})
        if not obj:
            continue
        seen.add(sid)
        out.append({
            "date": d, "release": (meta.get("title") or sid).split(",")[0],
            "value": _fmt_release_value(r.get("first_value"), meta.get("units")),
            "object": obj["title"], "route": obj["route"],
        })
    return sorted(out, key=lambda x: x["date"])[:5]


def _due(conn, as_of: str, reg_by_id: dict, idx_by_id: dict, rates_doc: dict) -> list[dict]:
    """Releases expected in the next seven days, holiday aware."""
    if not as_of:
        return []
    holidays = load_holidays()
    end = (date.fromisoformat(as_of) + timedelta(days=7)).isoformat()
    book = rules_mod.Book(conn)
    reg = {s["id"]: s for s in load_series()}
    out = []
    seen = set()
    for s in reg.values():
        if s.get("role") != "core" or s.get("freq") not in ("W", "M", "Q"):
            continue
        sid = s["id"]
        rows = book.upto(sid, as_of)
        if not rows:
            continue
        st = rules_mod.series_staleness(book, sid, rows[-1][0], as_of, reg)
        exp, _note = expected_release(st.get("next_release_expected"), as_of,
                                      st.get("release_interval_days") or s.get("release_interval_days"), holidays)
        if not exp or not (as_of < exp <= end):
            continue
        oid = _object_for_series(sid)
        obj = idx_by_id.get(oid or "", {})
        if not obj:
            continue
        name = (s.get("title") or sid).split(",")[0]
        key = (exp, name)
        if key in seen:
            continue
        seen.add(key)
        out.append({"date": exp, "release": name, "object": obj["title"], "route": obj["route"]})
    for leg in rates_doc.get("legs", []):
        exp = leg.get("next_release_expected")
        if not exp or not (as_of < exp <= end) or leg.get("freq") == "D":
            continue
        name = "Fed H.4.1 holdings" if "Fed holdings" in leg["leg"] else leg["leg"].split(" (")[0]
        key = (exp, name)
        if key in seen:
            continue
        seen.add(key)
        out.append({"date": exp, "release": name, "object": "US rate complex", "route": "#/us/rates"})
    return sorted(out, key=lambda x: (x["date"], x["release"]))[:6]


def build_board(tiles: list[dict], as_of: str, out_dir, conn, object_index: list[dict],
                rates_doc: dict) -> dict:
    """The board in the v1.0 shape: status counts, places by columns, strip, second screen."""
    idx_by_id = {o["id"]: o for o in object_index}
    reg_by_id = {s["id"]: s for s in load_series()}
    by_tile = {t["id"]: t for t in tiles}
    late_inputs = []
    places = []
    for place in PLACES:
        cells = []
        if place["id"] == "us":
            for col in BOARD_COLUMNS:
                t = by_tile.get(col["id"])
                if t:
                    cell = _tile_cell(t, col["id"])
                    late_inputs.extend(cell.get("stale_inputs") or [])
                    cells.append(cell)
                else:
                    cells.append({"column": col["id"], "state": "not_built",
                                  "route": CELL_ROUTES["us"][col["id"]], "word": "Not built",
                                  "word2": None, "input": None, "value": None, "horizon": None,
                                  "since": None, "badges": []})
        else:
            for col in BOARD_COLUMNS:
                cells.append({"column": col["id"], "state": "not_built",
                              "route": CELL_ROUTES[place["id"]][col["id"]], "word": "Not built",
                              "word2": None, "input": None, "value": None, "horizon": None,
                              "since": None, "badges": []})
        places.append({**place, "state": "live" if place["id"] == "us" else "not_built", "cells": cells})

    live = sum(1 for o in object_index if o["state"] == "live")
    strip = []
    for item in BOARD_STRIP:
        obj = idx_by_id.get(item["object_id"], {})
        strip.append({**item, "state": obj.get("state", "not_built"),
                      "word": "Not built" if obj.get("state") != "live" else "Live"})

    other = []
    for oid in BOARD_OTHER_OBJECTS:
        obj = idx_by_id.get(oid)
        if not obj:
            continue
        row = {"id": oid, "title": obj["title"], "route": obj["route"], "place": obj["place"],
               "place_id": obj.get("place_id"), "state": obj["state"], "word": "Not built", "note": None}
        if oid == "US.OBJ.RATES" and rates_doc:
            row["word"] = (rates_doc.get("read") or {}).get("label") or "Live"
            dims = (rates_doc.get("read") or {}).get("evidence", {}).get("features", {}).get("dimensions", {})
            lv = dims.get("level", {})
            mv = dims.get("momentum", {})
            if lv.get("value") is not None:
                row["note"] = f"10y {lv['value']:.2f}%, {mv.get('chg63_bp', 0):+.0f} bp in 63d"
            legs = rates_doc.get("legs", [])
            missing = rates_doc.get("missing_legs", [])
            row["sure"] = (f"{len(legs)} of {len(legs) + len(missing)} legs present, "
                           f"{sum(1 for l in legs if l.get('stale'))} stale")
        other.append(row)

    return {
        "generated_at": utcnow(),
        "as_of": as_of,
        "status": {
            "inputs_late": len(late_inputs),
            "inputs_late_ids": late_inputs,
            "places": len(PLACES),
            "objects_total": len(object_index),
            "objects_live": live,
            "objects_not_built": len(object_index) - live,
            "data_cutoff": max((t.get("data_cutoff") or "" for t in tiles), default=as_of),
        },
        "columns": BOARD_COLUMNS,
        "places": places,
        "strip": strip,
        "other_objects": other,
        "came_out": _came_out(out_dir, as_of, reg_by_id, idx_by_id),
        "due": _due(conn, as_of, reg_by_id, idx_by_id, rates_doc),
        "note": BOARD_NOTE,
        "tiles": tiles,
    }


def build_sources(conn, out_dir, object_index: list[dict], rates_doc: dict) -> dict:
    """Sources, their health today, and every named gap (short first version)."""
    reg = load_series()
    groups: dict[tuple, dict] = {}
    for s in reg:
        if s.get("adapter") == "derived" or s.get("policy") == "derived":
            continue
        key = (s.get("source") or "Unknown", s.get("adapter") or "")
        g = groups.setdefault(key, {"name": key[0], "adapter": key[1], "url": SOURCE_URLS.get(key[1]),
                                    "series": 0, "latest": None})
        g["series"] += 1
        latest = _latest_obs(conn, s["id"])
        if latest and (g["latest"] is None or latest["obs_date"] > g["latest"]):
            g["latest"] = latest["obs_date"]
    sources = []
    for g in sorted(groups.values(), key=lambda x: x["name"]):
        sources.append({
            **g,
            "terms": "Not read for v1.0. The public site shows derived values and the source link.",
            "health": "live" if g["latest"] else "no data",
        })
    gaps = [{"object": "US rate complex", "route": "#/us/rates", "leg": leg, "reason": why}
            for _part, leg, why in MISSING_LEGS]
    for obj in object_index:
        if obj["state"] == "live":
            continue
        for leg in obj.get("planned_legs", []):
            if "missing" in leg.lower():
                gaps.append({"object": obj["title"], "route": obj["route"], "leg": leg, "reason": "Planned gap."})
    return {
        "generated_at": utcnow(),
        "sources": sources,
        "gaps": gaps,
        "note": "Terms not read means the source is linked, not copied. A gap is named, never filled silently.",
    }


MANIFEST_DESCRIPTIONS = {
    "board.json": "Board state table and counts",
    "series.json": "Series registry and observations",
    "rules.json": "Rule texts, versions and hashes",
    "benchmarks.json": "Naive benchmarks and chance rates for tile rules",
    "glossary.json": "Glossary terms",
    "provenance.json": "Tile inputs and provenance",
    "releases.json": "Release ledger rows",
    "graph.json": "Links between series and their claim cards",
    "rates.json": "US rate complex object read",
    "sources.json": "Sources, health and gaps",
    "objects/index.json": "All 27 object pages with state, step and planned legs",
    "objects/live.json": "Live object records by id",
    "objects/US.OBJ.RATES.json": "US rate complex object page data",
    "objects/US.OBJ.RATES.detail.json": "US rate complex compare tabs and auction rows",
}


def write_manifest(out_dir=SITE_DATA) -> dict:
    """List every exported data file with size and date for the export page."""
    files = []
    for path in sorted(out_dir.rglob("*.json")):
        rel = str(path.relative_to(out_dir)).replace("\\", "/")
        if rel == "manifest.json":
            continue
        files.append({
            "file": rel,
            "bytes": path.stat().st_size,
            "generated_at": utcnow(),
            "description": MANIFEST_DESCRIPTIONS.get(rel, "Object page data"),
        })
    doc = {"generated_at": utcnow(), "files": files,
           "note": "Open files are for your own model or chart. Fields are described in each file."}
    (out_dir / "manifest.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"files": len(files)}


def export_all(conn: sqlite3.Connection, out_dir=SITE_DATA) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    reg = load_series()
    by_id = {s["id"]: s for s in reg}
    tiles = []
    as_of = None
    for rule in RULES:
        r = _latest_state(conn, rule["id"])
        if not r:
            continue
        as_of = max(as_of or r["as_of"], r["as_of"])
        ev = json.loads(r["evidence"])
        hist = [{"as_of": x["as_of"], "label": x["label"]}
                for x in conn.execute(
                    "SELECT as_of, label FROM v_state_current WHERE rule_id=? AND rule_version=? ORDER BY as_of",
                    (rule["id"], r["rule_version"]))]
        tiles.append({
            "id": rule["tile"], "rule_id": rule["id"], "rule_version": r["rule_version"],
            "title": rule["title"], "label": r["label"],
            "sublabel": ev.get("sublabel"),
            "sublabel_window": _sublabel_window(rule["tile"], ev),
            "as_of": r["as_of"], "data_cutoff": r["data_cutoff"], "computed_at": r["computed_at"],
            "text": rule["text"], "evidence": ev, "history": hist,
            "rule_sha256": r["rule_sha256"],
        })
    from . import library as library_mod
    from . import objects as objects_mod
    object_index = objects_mod.object_index()
    library_mod.export_library(conn, out_dir)
    rates_doc = {}
    rates_path = out_dir / "rates.json"
    if rates_path.exists():
        try:
            rates_doc = json.loads(rates_path.read_text(encoding="utf-8"))
        except ValueError:
            rates_doc = {}
    board = build_board(tiles, as_of, out_dir, conn, object_index, rates_doc)
    (out_dir / "board.json").write_text(json.dumps(board, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    series_out = []
    for s in reg:
        obs = _series_obs(conn, s["id"])
        latest = obs[-1] if obs else None
        series_out.append({
            "id": s["id"], "title": s["title"], "role": s.get("role"), "units": s.get("units"),
            "freq": s.get("freq"), "channel": s.get("channel"), "board_tile": s.get("board_tile"),
            "policy": s.get("policy"), "store": s.get("store"), "source": s.get("source"),
            "source_series_id": s.get("source_series_id"), "revision_class": s.get("revision_class"),
            "vintage_mode": s.get("vintage_mode"), "vintage_source": s.get("vintage_source"),
            "note": s.get("note", ""), "latest": latest, "observations": obs,
        })
    (out_dir / "series.json").write_text(json.dumps({"series": series_out}, ensure_ascii=False), encoding="utf-8")

    rules_out = [{"id": r["id"], "version": RULE_VERSION, "title": r["title"], "tile": r["tile"],
                  "kind": "tile", "text": r["text"], "inputs": r["inputs"], "sha256": rule_hash(r)}
                 for r in RULES]
    rules_out += [{"id": r["id"], "version": RULE_VERSION, "title": r["title"], "tile": None,
                   "kind": "object", "text": r["text"], "inputs": r["inputs"], "sha256": rule_hash(r)}
                  for r in rules_mod.OBJECT_RULES]
    (out_dir / "rules.json").write_text(json.dumps({"rules": rules_out, "pairs": [p[0] for p in PAIRS]},
                                                    ensure_ascii=False, indent=1), encoding="utf-8")

    bench = benchmarks.compute(conn)
    (out_dir / "benchmarks.json").write_text(
        json.dumps({"generated_at": utcnow(), "vintage_policy": benchmarks.VINTAGE_NOTE, "rules": bench},
                   ensure_ascii=False, indent=1), encoding="utf-8")

    # Labels, flags and counts only; RTDSM vintage values stay local (04_US.md section 9).
    revisions = rules_mod.revision_summary(conn, as_of)["public"]
    (out_dir / "revisions.json").write_text(json.dumps(revisions, ensure_ascii=False, indent=1), encoding="utf-8")

    graph_out = graph.export_graph(conn)
    (out_dir / "graph.json").write_text(json.dumps(graph_out, ensure_ascii=False, indent=1), encoding="utf-8")

    g = load_glossary()
    (out_dir / "glossary.json").write_text(json.dumps({"terms": g["terms"]}, ensure_ascii=False, default=str), encoding="utf-8")

    prov = []
    for t in tiles:
        ev = t["evidence"]
        prov.append({
            "tile": t["id"], "rule_id": t["rule_id"], "rule_version": t["rule_version"],
            "rule_sha256": t["rule_sha256"], "as_of": t["as_of"], "data_cutoff": t["data_cutoff"],
            "computed_at": t["computed_at"],
            "inputs": [{"series_id": i["series_id"], "obs_date": i["obs_date"],
                        "source": by_id.get(i["series_id"], {}).get("source"),
                        "units": by_id.get(i["series_id"], {}).get("units"),
                        "revision_class": by_id.get(i["series_id"], {}).get("revision_class"),
                        "vintage": by_id.get(i["series_id"], {}).get("vintage_source")}
                       for i in ev["inputs"]],
            "missing": ev.get("missing", []),
            "ragged_edge": ev.get("ragged_edge"),
        })
    (out_dir / "provenance.json").write_text(json.dumps({"tiles": prov}, ensure_ascii=False, indent=1), encoding="utf-8")
    rates = build_rates(conn, out_dir)
    engines_mod.export_engines(conn, out_dir)
    objects_out = objects_mod.export_objects(conn, out_dir)
    rates_doc = json.loads((out_dir / "rates.json").read_text(encoding="utf-8")) if (out_dir / "rates.json").exists() else {}
    sources_doc = build_sources(conn, out_dir, object_index, rates_doc)
    (out_dir / "sources.json").write_text(json.dumps(sources_doc, ensure_ascii=False, indent=1), encoding="utf-8")
    manifest = write_manifest(out_dir)
    return {"tiles": len(tiles), "series": len(series_out), "as_of": as_of, "benchmarks": len(bench),
            "edges": len(graph_out["edges"]), "rates_legs": rates.get("legs", 0),
            "objects": len(objects_out), "manifest_files": manifest["files"],
            "board_places": len(board["places"]), "sources": len(sources_doc["sources"]),
            "gaps": len(sources_doc["gaps"])}


def _sublabel_window(tile, ev):
    """Text shown beside the sub-label. Net liquidity's percentile window is shorter than 10 years."""
    f = ev.get("features", {})
    if tile == "policy_liquidity" and f.get("net_liquidity_window_years") is not None:
        return f"window: {f['net_liquidity_window_years']} years"
    return None


def _sublabel(tile, ev):
    f = ev.get("features", {})
    if tile == "policy_liquidity":
        # liquidity sub-label recomputed from evidence is not stored in features; keep simple
        return f.get("liquidity")
    if tile == "external":
        return f.get("position")
    if tile == "market_pricing":
        return f.get("driver")
    return None
