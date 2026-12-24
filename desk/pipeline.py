"""Stage 1 pipeline: init, fetch, derive, rules, export, ledger."""
from __future__ import annotations

import sqlite3
from datetime import date

from . import adapters, benchmarks, derive, export, graph, ledger, rules, store
from .config import TODAY, connect, core_series, init_db, load_series, register_series, utcnow

TREASURY_START = 2005
BLS_START = 2005

# Planned trial rows (docs/12 section 9.3, docs/13 section 5). Written before the first evaluation.
TRIALS = [
    ("RT-US-001", "growth_slack", "US.T1.GROWTH_SLACK"),
    ("RT-US-002", "inflation", "US.T2.INFLATION"),
    ("RT-US-003", "policy_liquidity", "US.T3.POLICY_LIQUIDITY"),
    ("RT-US-004", "external", "US.T4.EXTERNAL"),
    ("RT-US-005", "market_pricing", "US.T5.MARKET_PRICING"),
    ("RT-US-006", "curve_regime", "US.D1.CURVE_REGIME"),
    ("RT-US-007", "rates_complex", "US.R1.RATES"),
]


def init() -> sqlite3.Connection:
    conn = connect()
    init_db(conn)
    register_series(conn, load_series())
    seed_trials(conn)
    graph.seed(conn)
    return conn


def seed_trials(conn: sqlite3.Connection) -> None:
    by_id = {r["id"]: r for r in rules.RULES + rules.OBJECT_RULES}
    now = utcnow()
    for trial_id, family, rule_id in TRIALS:
        r = by_id.get(rule_id)
        sha = rules.rule_hash(r) if r else None
        text = r["text"] if r else "Curve classifier (docs/12 section 5)."
        conn.execute(
            """INSERT OR IGNORE INTO rule_trial (trial_id, family, target, rule_id, rule_version,
                 config_sha256, hypothesis, sample_start, sample_end, vintage_policy, break_policy,
                 embargo_months, metrics_json, outcome, notes, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (trial_id, family, "label", rule_id, rules.RULE_VERSION, sha, text, "2010-01-01",
             "2026-11-30", "RTDSM archive where available, else snapshot_only", "none", 3, "{}",
             "planned", "Frozen before first evaluation (docs/12 section 9.3).", now),
        )
    conn.commit()


def fetch_series() -> list[dict]:
    """Every registered series that is fetched from a source: the 19 core series plus rate complex legs."""
    return [s for s in load_series() if s.get("policy") != "derived"]


def _store_chunks(conn, sid, chunks, run_id) -> int:
    n = 0
    for ch in chunks:
        snap = store.save_snapshot(conn, sid, ch["endpoint"], ch["url"], ch["content"], ch["ctype"],
                                   ch["status"], run_id)
        n += store.put_observations(conn, sid, ch["rows"], "raw", snap, run_id, "raw")
    return n


def fetch_all(conn: sqlite3.Connection, only: set[str] | None = None) -> dict:
    """Fetch every core series. Persisted series get raw snapshots and observations.
    Ephemeral series (FRED convenience) stay in memory and are returned for derive."""
    series = fetch_series()
    if only:
        series = [s for s in series if s["id"] in only]
    run_id = store.run_start(conn, "fetch_us")
    ephemeral: dict[str, list[tuple[str, float]]] = {}
    summary: dict[str, object] = {}
    errors: dict[str, str] = {}
    total = 0
    this_year = date.today().year

    # Treasury CSVs are shared per year across columns
    for kind, adapter in (("nominal", "treasury_nominal"), ("real", "treasury_real")):
        group = [s for s in series if s.get("adapter") == adapter]
        if not group:
            continue
        cols = {s["id"]: s["source_series_id"] for s in group}
        try:
            got = adapters.fetch_treasury_columns(cols, kind, list(range(TREASURY_START, this_year + 1)))
        except Exception as e:  # noqa: BLE001
            for s in group:
                errors[s["id"]] = adapters.redact(str(e))[:200]
            continue
        for s in group:
            chunks = got.get(s["id"], [])
            n = _store_chunks(conn, s["id"], chunks, run_id)
            summary[s["id"]] = n
            total += n

    # ACM term premia and risk-neutral yields: one xls file feeds every column
    acm_group = [s for s in series if s.get("adapter") == "acm"]
    if acm_group:
        cols = {s["id"]: s["source_series_id"] for s in acm_group}
        try:
            got = adapters.fetch_acm_many(cols)
        except Exception as e:  # noqa: BLE001
            for s in acm_group:
                errors[s["id"]] = adapters.redact(str(e))[:200]
            got = {}
        for s in acm_group:
            if s["id"] in errors:
                continue
            n = _store_chunks(conn, s["id"], got.get(s["id"], []), run_id)
            summary[s["id"]] = n
            total += n
        if got:
            store.prune_snapshots(conn, "nyfed_acm", 1)

    # BLS series share one request per 10-year window
    bls_group = [s for s in series if s.get("adapter") == "bls"]
    bls_got: dict[str, list[dict]] = {}
    if bls_group:
        try:
            bls_got = adapters.fetch_bls_many([s["source_series_id"] for s in bls_group], BLS_START, this_year)
        except Exception as e:  # noqa: BLE001
            for s in bls_group:
                errors[s["id"]] = adapters.redact(str(e))[:200]

    for s in series:
        sid = s["id"]
        adapter = s.get("adapter")
        if adapter in ("treasury_nominal", "treasury_real", "acm"):
            continue
        try:
            if adapter == "bls":
                if sid in errors:
                    continue
                chunks = bls_got.get(s["source_series_id"], [])
                if not chunks:
                    errors[sid] = "BLS returned no data"
                    continue
            elif adapter == "nyfed_effr":
                chunks = adapters.fetch_effr("2010-01-01", TODAY)
            elif adapter == "nyfed_onrrp":
                chunks = adapters.fetch_onrrp("2013-01-01", TODAY)
            elif adapter == "dts_tga":
                chunks = adapters.fetch_dts_tga("2006-01-01")
            elif adapter == "bea_gdp":
                chunks = adapters.fetch_bea("T10101", "1", "Q", match="Gross domestic product")
            elif adapter == "bea_pce":
                chunks = adapters.fetch_bea("T20804", "25", "M", match="excluding food and energy")
            elif adapter == "fred_csv":
                rows = adapters.fetch_fred_csv(s["source_series_id"])
                if rows:
                    ephemeral[sid] = rows
                summary[sid] = len(rows)
                continue
            else:
                errors[sid] = f"unknown adapter {adapter}"
                continue
        except Exception as e:  # noqa: BLE001
            errors[sid] = adapters.redact(str(e))[:200]
            continue
        if s.get("policy") == "ephemeral":
            rows = []
            for ch in chunks:
                rows.extend((d, v) for d, _p, v, _st, _fn in ch["rows"])
            if rows:
                ephemeral[sid] = sorted(rows)
            summary[sid] = len(rows)
            continue
        n = _store_chunks(conn, sid, chunks, run_id)
        summary[sid] = n
        total += n

    # Treasury auction results (supply and demand leg, docs/13). Stored in the auction table.
    try:
        au = adapters.fetch_auctions([("Note", "2-Year"), ("Note", "10-Year"), ("Bond", "30-Year")])
        for ch in au["chunks"]:
            store.save_snapshot(conn, "US.RC.AUCTIONS", ch["endpoint"], ch["url"], ch["content"],
                                ch["ctype"], ch["status"], run_id)
        now = utcnow()
        for x in au["rows"]:
            conn.execute(
                """INSERT OR REPLACE INTO auction (auction_date, security_type, security_term, high_yield,
                     bid_to_cover, offering_amt, total_accepted, dealer_share, indirect_share, reopening,
                     source_url, fetched_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (x["auction_date"], x["security_type"], x["security_term"], x["high_yield"], x["bid_to_cover"],
                 x["offering_amt"], x["total_accepted"], x["dealer_share"], x["indirect_share"], x["reopening"],
                 x["source_url"], now),
            )
        summary["US.RC.AUCTIONS"] = len(au["rows"])
    except Exception as e:  # noqa: BLE001
        errors["US.RC.AUCTIONS"] = adapters.redact(str(e))[:200]

    conn.commit()
    status = "ok" if not errors else "partial"
    store.run_finish(conn, run_id, status, total, "; ".join(f"{k}: {v}" for k, v in errors.items()) or None)
    return {"run_id": run_id, "rows": total, "series": summary, "errors": errors, "ephemeral": ephemeral}


def run_derive(conn: sqlite3.Connection, ephemeral: dict | None = None) -> dict:
    ephemeral = ephemeral or {}
    run_id = store.run_start(conn, "derive_us")
    counts = {}
    counts["US.S6.BREAKEVEN_10Y"] = derive.compute_breakeven(conn, run_id)
    for mat, nom, real in (("5Y", "US.S6.UST_5Y", "US.S6.UST_5Y_REAL"),
                           ("20Y", "US.S6.UST_20Y", "US.S6.UST_20Y_REAL"),
                           ("30Y", "US.S6.UST_30Y", "US.S6.UST_30Y_REAL")):
        counts[f"US.S6.BREAKEVEN_{mat}"] = derive.compute_breakeven_pair(conn, nom, real,
                                                                        f"US.S6.BREAKEVEN_{mat}", run_id)
    counts["US.S6.BE_5Y5Y"] = derive.compute_forward_breakeven(conn, run_id)
    counts["US.S6.FWD"] = derive.compute_forwards(conn, run_id)
    counts["US.S6.SPREADS"] = derive.compute_spreads(conn, run_id)
    if "US.S4.FED_ASSETS" in ephemeral:
        counts["US.S4.NET_LIQ"] = derive.compute_net_liq(conn, ephemeral["US.S4.FED_ASSETS"], run_id)
    if "US.S2.CLAIMS" in ephemeral:
        counts["US.S2.CLAIMS"] = derive.compute_claims(conn, ephemeral["US.S2.CLAIMS"], run_id)
    if "US.S5.DOLLAR_BROAD" in ephemeral:
        counts["US.S5.DOLLAR_BROAD"] = derive.compute_dollar(conn, ephemeral["US.S5.DOLLAR_BROAD"], run_id)
    store.run_finish(conn, run_id, "ok", sum(counts.values()))
    return counts


def run_rules(conn: sqlite3.Connection, history_start: str = "2010-01-01") -> dict:
    seed_trials(conn)
    records = rules.evaluate(conn, history_start)
    latest: dict[str, str] = {}
    for r in records:
        if r["as_of"] == max(x["as_of"] for x in records if x["rule_id"] == r["rule_id"]):
            latest[r["rule_id"]] = r["label"] + (f" / {r['sublabel']}" if r.get("sublabel") else "")
    bench = benchmarks.record(conn)
    obj = benchmarks.record_object(conn)
    return {"records": len(records), "latest": latest,
            "benchmarks": {k: {"months": v.get("sample", {}).get("months"),
                               "persistence": v.get("persistence_share"),
                               "modal": v.get("modal_share")} for k, v in bench.items()},
            "object_benchmarks": {k: {"months": v.get("sample", {}).get("months"),
                                      "persistence": v.get("persistence_share"),
                                      "modal": v.get("modal_share")} for k, v in {"US.R1.RATES": obj}.items()}}


def run_export(conn: sqlite3.Connection) -> dict:
    out = export.export_all(conn)
    led = ledger.write_ledger(conn)
    out["ledger_rows"] = led["rows"]
    return out


def doctor() -> dict:
    """Report setup facts without printing any secret value."""
    import os

    from .config import DB_PATH, ROOT

    conn = connect()
    one = lambda sql: conn.execute(sql).fetchone()[0]  # noqa: E731
    return {
        "env_file": str(ROOT / ".env"),
        "env_file_exists": (ROOT / ".env").exists(),
        "bea_api_key_set": bool(os.environ.get("BEA_API_KEY")),
        "db": str(DB_PATH),
        "series_registered": one("SELECT COUNT(*) FROM series"),
        "observations": one("SELECT COUNT(*) FROM observation"),
        "latest_obs_date": one("SELECT MAX(obs_date) FROM observation"),
        "state_records": one("SELECT COUNT(*) FROM state_record"),
        "rule_trials": one("SELECT COUNT(*) FROM rule_trial"),
        "edges": one("SELECT COUNT(*) FROM causal_edge"),
        "snapshots": one("SELECT COUNT(*) FROM snapshot"),
    }


def build(only: set[str] | None = None, history_start: str = "2010-01-01") -> dict:
    conn = init()
    f = fetch_all(conn, only)
    d = run_derive(conn, f["ephemeral"])
    r = run_rules(conn, history_start)
    e = run_export(conn)
    return {"fetch": {k: v for k, v in f.items() if k != "ephemeral"}, "derive": d,
            "rules": r, "export": e}
