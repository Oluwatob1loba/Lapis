"""Stage 1 pipeline: init, fetch, derive, rules, export, ledger."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import date

from . import adapters, benchmarks, derive, export, graph, ledger, migrate, rules, store
from .config import TODAY, connect, core_series, init_db, load_series, period_end, register_series, series_by_id, utcnow

TREASURY_START = 2005
BLS_START = 2005
RTDSM_SERIES = {"US.S1.GDP_REAL", "US.S1.PAYROLLS", "US.S1.UNRATE", "US.S3.CPI_CORE"}

# Step 4 primary routes: registry series id -> parsed source key.
H41_SERIES = {
    "US.S4.FED_ASSETS_H41": "total_assets",
    "US.S6.H41_TREASURIES": "treasuries",
    "US.S6.H41_MBS": "mbs",
    "US.S6.H41_RESERVES": "reserves",
    "US.S6.H41_RRP_TOTAL": "rrp_total",
    "US.S6.H41_ON_RRP": "on_rrp",
    "US.S6.H41_TGA": "tga",
    "US.S6.H41_CIC": "cic",
    "US.S6.H41_TOTAL_LIABC": "total_liabc",
}
H10_SERIES = {
    "US.S5.DOLLAR_BROAD_H10": "broad",
    "US.S5.DOLLAR_AFE": "afe",
    "US.S5.DOLLAR_EME": "eme",
    "US.S5.CNY_PER_USD": "cny",
}
TIC_SERIES = {
    "US.S6.TIC_TOTAL": "tic_total",
    "US.S6.TIC_OFFICIAL": "tic_official",
    "US.S6.TIC_NET_SALES": "tic_net_sales",
    "US.S6.TIC_VALCHG": "tic_valchg",
    "US.S6.TIC_OLD_BASIS": "tic_old_basis",
}

# Planned trial rows (docs/12 section 9.3, docs/13 section 5). Written before the first evaluation.
TRIALS = [
    ("RT-US-001", "growth_slack", "US.T1.GROWTH_SLACK"),
    ("RT-US-002", "inflation", "US.T2.INFLATION"),
    ("RT-US-003", "policy_liquidity", "US.T3.POLICY_LIQUIDITY"),
    ("RT-US-004", "external", "US.T4.EXTERNAL"),
    ("RT-US-005", "market_pricing", "US.T5.MARKET_PRICING"),
    ("RT-US-006", "curve_regime", "US.D1.CURVE_REGIME"),
    ("RT-US-007", "rates_complex", "US.R1.RATES"),
    ("RT-US-008", "growth_vector", "US.V1.GROWTH"),
    ("RT-US-009", "inflation_vector", "US.V2.INFLATION"),
    ("RT-US-011", "external_vector", "US.V4.EXTERNAL"),
    ("RT-US-012", "balance_sheet_vector", "US.V5.BALANCE_SHEET"),
]


def run_migrate() -> dict:
    """Back up the database, add P-1 columns and replace formula publication dates."""
    conn = connect()
    init_db(conn)
    return migrate.migrate(conn)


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
        if r:
            # A trial row seeded before its rule existed records the frozen definition here,
            # while it is still planned and before any evaluation.
            conn.execute(
                """UPDATE rule_trial SET config_sha256=?, hypothesis=?
                   WHERE trial_id=? AND config_sha256 IS NULL""",
                (sha, text, trial_id),
            )
    conn.commit()


def fetch_series() -> list[dict]:
    """Every registered series that is fetched from a source: the 19 core series plus rate complex legs."""
    return [s for s in load_series() if s.get("policy") != "derived"]


def _resolve_row(conn, sid: str, obs_date: str, value: float, meta: dict, cal: dict) -> tuple[str, str]:
    """Publication date for a new or revised observation (P-1). Calendar date when the agency
    release is known, else the first-seen date. Never a formula."""
    pe = period_end(obs_date, meta.get("freq") or "D")
    source = meta.get("source")
    for (c_source, _release, c_pe), (released_at, basis) in cal.items():
        if c_source == source and c_pe == pe:
            return released_at, basis
    return TODAY, "observed"


def _store_chunks(conn, sid, chunks, run_id, cal=None, meta=None) -> int:
    """Write snapshots and only new or revised observation rows. Existing publication dates
    and bases are preserved, so a daily fetch never invents a date for history."""
    cal = cal if cal is not None else {}
    meta = meta if meta is not None else {}
    existing = {
        r["obs_date"]: (r["published_at"], r["published_basis"], r["value"])
        for r in conn.execute(
            "SELECT obs_date, published_at, published_basis, value FROM observation "
            "WHERE series_id=? AND origin='raw' AND transform_id='raw' ORDER BY published_at", (sid,)
        )
    }
    n = 0
    for ch in chunks:
        snap = store.save_snapshot(conn, sid, ch["endpoint"], ch["url"], ch["content"], ch["ctype"],
                                   ch["status"], run_id)
        rows = []
        for obs_date, _pub, value, status, footnote in ch["rows"]:
            if value is None:
                continue
            prev = existing.get(obs_date)
            if prev and prev[2] == float(value) and prev[1]:
                continue  # unchanged: keep the stored publication date and basis
            pub, basis = _resolve_row(conn, sid, obs_date, float(value), meta, cal)
            rows.append((obs_date, pub, float(value), status, footnote, basis))
            existing[obs_date] = (pub, basis, float(value))
        n += store.put_observations(conn, sid, rows, "raw", snap, run_id, "raw")
    return n


def _store_rtdsm_chunks(conn, sid, chunks, run_id) -> int:
    """Append-only vintage rows, origin='rtdsm'. Change-only rows are already deduplicated."""
    existing = {
        (r["obs_date"], r["published_at"])
        for r in conn.execute(
            "SELECT obs_date, published_at FROM observation WHERE series_id=? AND origin='rtdsm'", (sid,))
    }
    n = 0
    for ch in chunks:
        snap = store.save_snapshot(conn, sid, ch["endpoint"], ch["url"], ch["content"],
                                   ch["ctype"], ch["status"], run_id)
        rows = [r for r in ch["rows"] if (r[0], r[1]) not in existing]
        n += store.put_observations(conn, sid, rows, "rtdsm", snap, run_id, "raw", "assumed")
        existing.update((r[0], r[1]) for r in rows)
    return n


def _store_dol_history_chunks(conn, sid, chunks, run_id) -> int:
    """Append-only DOL national SA claims history, origin='dol_history'."""
    existing = {
        (r["obs_date"], r["published_at"])
        for r in conn.execute(
            "SELECT obs_date, published_at FROM observation WHERE series_id=? AND origin='dol_history'", (sid,))
    }
    n = 0
    for ch in chunks:
        snap = store.save_snapshot(conn, sid, ch["endpoint"], ch["url"], ch["content"],
                                   ch["ctype"], ch["status"], run_id)
        rows = [r for r in ch["rows"] if (r[0], r[1]) not in existing]
        n += store.put_observations(conn, sid, rows, "dol_history", snap, run_id, "raw", "assumed")
        existing.update((r[0], r[1]) for r in rows)
    return n


def _log_source_codes(conn, source: str, sid_map: dict, code_map: dict) -> None:
    """OPEN-R03: record the series codes resolved by description at first fetch."""
    now = utcnow()
    for sid, key in sid_map.items():
        info = code_map.get(key) if code_map else None
        if not info:
            continue
        conn.execute(
            """INSERT OR IGNORE INTO source_code_log
               (source, series_id, code, description, unit, aliases, first_seen_at)
               VALUES (?,?,?,?,?,?,?)""",
            (source, sid, info.get("code", ""), info.get("description", ""), info.get("unit", ""),
             json.dumps(info.get("aliases", [])), now),
        )
    conn.commit()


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
    reg = series_by_id()
    cal = migrate.calendar_lookup(conn)

    # Step 4 primary routes: one download per source feeds every registered leg.
    h41_bundle = None
    h10_bundle = None
    dol_bundle = None
    tic_bundle = None
    if any(s["id"] in H41_SERIES for s in series):
        try:
            h41_bundle = adapters.fetch_fed_h41()
            _log_source_codes(conn, "Fed H.4.1", H41_SERIES, h41_bundle[1])
        except Exception as e:  # noqa: BLE001
            errors["fed_h41"] = adapters.redact(str(e))[:200]
    if any(s["id"] in H10_SERIES for s in series):
        try:
            h10_bundle = adapters.fetch_fed_h10()
            _log_source_codes(conn, "Fed H.10", H10_SERIES, h10_bundle[1])
        except Exception as e:  # noqa: BLE001
            errors["fed_h10"] = adapters.redact(str(e))[:200]
    if any(s["id"] == "US.S2.CLAIMS_DOL" for s in series):
        try:
            dol_bundle = adapters.fetch_dol_claims()
        except Exception as e:  # noqa: BLE001
            errors["dol_claims"] = adapters.redact(str(e))[:200]
    if any(s["id"] in TIC_SERIES for s in series):
        try:
            tic_bundle = adapters.fetch_tic()
            _log_source_codes(conn, "US Treasury TIC", TIC_SERIES, {
                "tic_total": {"code": "slt_table3 Grand Total for_treas_pos"},
                "tic_official": {"code": "slt_table5 Of Which: Foreign Official"},
                "tic_net_sales": {"code": "slt_table3 Grand Total for_treas_net"},
                "tic_valchg": {"code": "slt_table3 Grand Total for_lt_treas_valchg"},
                "tic_old_basis": {"code": "mfhhis01 Grand Total"},
            })
        except Exception as e:  # noqa: BLE001
            errors["tic"] = adapters.redact(str(e))[:200]

    def store_chunks(sid, chunks):
        return _store_chunks(conn, sid, chunks, run_id, cal, reg.get(sid, {}))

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
            n = store_chunks(s["id"], chunks)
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
            n = store_chunks(s["id"], got.get(s["id"], []))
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

    # BLS flat files: one download per file feeds every registered series in that file
    bls_flat_groups: dict[tuple[str, str], list[dict]] = {}
    for s in series:
        if s.get("adapter") == "bls_flat":
            key = (s.get("bls_program") or "cu", s.get("bls_file") or "")
            bls_flat_groups.setdefault(key, []).append(s)
    bls_flat_got: dict[str, list[dict]] = {}
    for (program, filename), group in bls_flat_groups.items():
        try:
            bls_flat_got.update(adapters.fetch_bls_flat([s["source_series_id"] for s in group],
                                                        program, filename))
        except Exception as e:  # noqa: BLE001
            for s in group:
                errors[s["id"]] = adapters.redact(str(e))[:200]

    # NY Fed EFFR: one answer feeds EFFR and the target range bounds
    effr_group = [s for s in series if s.get("adapter") == "nyfed_effr"]
    effr_got: dict[str, list[dict]] = {}
    if effr_group:
        cols = {s["id"]: ("percentRate" if s.get("source_series_id") == "EFFR"
                          else s.get("source_series_id")) for s in effr_group}
        try:
            effr_got = adapters.fetch_effr_many(cols, "2010-01-01", TODAY)
        except Exception as e:  # noqa: BLE001
            for s in effr_group:
                errors[s["id"]] = adapters.redact(str(e))[:200]

    # DOL national seasonally adjusted initial claims history (OPEN-R01).
    if any(s["id"] == "US.S2.CLAIMS_DOL" for s in series):
        try:
            chunks = adapters.fetch_dol_claims_history()
            n = _store_dol_history_chunks(conn, "US.S2.CLAIMS_DOL", chunks, run_id)
            summary["US.S2.CLAIMS_DOL:dol_history"] = n
            total += n
        except Exception as e:  # noqa: BLE001
            errors["US.S2.CLAIMS_DOL:dol_history"] = adapters.redact(str(e))[:200]

    for s in series:
        sid = s["id"]
        adapter = s.get("adapter")
        if sid in RTDSM_SERIES:
            try:
                chunks = adapters.fetch_rtdsm(sid)
                n = _store_rtdsm_chunks(conn, sid, chunks, run_id)
                summary[f"{sid}:rtdsm"] = n
                total += n
            except Exception as e:  # noqa: BLE001
                errors[f"{sid}:rtdsm"] = adapters.redact(str(e))[:200]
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
            elif adapter == "bls_flat":
                if sid in errors:
                    continue
                chunks = bls_flat_got.get(s["source_series_id"], [])
                if not chunks:
                    errors[sid] = "BLS flat file returned no data"
                    continue
            elif adapter == "nyfed_effr":
                if sid in errors:
                    continue
                chunks = effr_got.get(sid, [])
                if not chunks:
                    errors[sid] = "NY Fed EFFR returned no data"
                    continue
            elif adapter == "nyfed_sofr":
                chunks = adapters.fetch_sofr("2018-04-02", TODAY)
            elif adapter == "bea_nipa":
                chunks = adapters.fetch_bea(s["bea_table"], s.get("bea_line", ""), s.get("bea_freq", "M"),
                                            match=s.get("bea_match"))
            elif adapter == "nyfed_onrrp":
                chunks = adapters.fetch_onrrp("2013-01-01", TODAY)
            elif adapter == "dts_tga":
                chunks = adapters.fetch_dts_tga("2006-01-01")
            elif adapter == "bea_gdp":
                chunks = adapters.fetch_bea("T10101", "1", "Q", match="Gross domestic product")
            elif adapter == "bea_pce":
                chunks = adapters.fetch_bea("T20804", "25", "M", match="excluding food and energy")
            elif adapter == "bea_pce_headline":
                chunks = adapters.fetch_bea("T20804", "by_description", "M",
                                            match="Personal consumption expenditures")
            elif adapter == "fred_csv":
                rows = adapters.fetch_fred_csv(s["source_series_id"])
                if rows:
                    ephemeral[sid] = rows
                summary[sid] = len(rows)
                continue
            elif adapter == "fed_h41":
                if h41_bundle is None:
                    errors[sid] = errors.get("fed_h41", "Fed H.4.1 bundle unavailable")
                    continue
                h41_rows, _codes, content = h41_bundle
                key = H41_SERIES[sid]
                chunks = [{"endpoint": "fed_h41_xml", "url": adapters.H41_ZIP_URL, "content": content,
                           "ctype": "application/zip", "status": 200,
                           "rows": [(d, None, v, "ok", None) for d, v in h41_rows[key]]}]
            elif adapter == "fed_h10":
                if h10_bundle is None:
                    errors[sid] = errors.get("fed_h10", "Fed H.10 bundle unavailable")
                    continue
                h10_rows, _codes, content = h10_bundle
                key = H10_SERIES[sid]
                chunks = [{"endpoint": "fed_h10_xml", "url": adapters.H10_ZIP_URL, "content": content,
                           "ctype": "application/zip", "status": 200,
                           "rows": [(d, None, v, "ok", None) for d, v in h10_rows[key]]}]
            elif adapter == "dol_claims":
                if dol_bundle is None:
                    errors[sid] = errors.get("dol_claims", "DOL claims PDF unavailable")
                    continue
                dol_rows, content = dol_bundle
                chunks = [{"endpoint": "dol_claims_pdf", "url": adapters.DOL_PDF_URL, "content": content,
                           "ctype": "application/pdf", "status": 200, "rows": dol_rows}]
            elif adapter in ("tic_slt5", "tic_slt3", "tic_mfhhis01"):
                if tic_bundle is None:
                    errors[sid] = errors.get("tic", "TIC bundle unavailable")
                    continue
                tic_rows, tic_chunks = tic_bundle
                key = TIC_SERIES[sid]
                src_chunk = next((c for c in tic_chunks if c["endpoint"] == adapter), tic_chunks[0])
                chunks = [{"endpoint": adapter, "url": src_chunk["url"], "content": src_chunk["content"],
                           "ctype": src_chunk["ctype"], "status": 200,
                           "rows": tic_rows[key]}]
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
        n = store_chunks(sid, chunks)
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
                     source_url, fetched_at, is_inflation_protected, is_floating, auction_group)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (x["auction_date"], x["security_type"], x["security_term"], x["high_yield"], x["bid_to_cover"],
                 x["offering_amt"], x["total_accepted"], x["dealer_share"], x["indirect_share"], x["reopening"],
                 x["source_url"], now, x["is_inflation_protected"], x["is_floating"], x["auction_group"]),
            )
        summary["US.RC.AUCTIONS"] = len(au["rows"])
    except Exception as e:  # noqa: BLE001
        errors["US.RC.AUCTIONS"] = adapters.redact(str(e))[:200]

    conn.commit()
    status = "ok" if not errors else "partial"
    store.run_finish(conn, run_id, status, total, "; ".join(f"{k}: {v}" for k, v in errors.items()) or None)
    return {"run_id": run_id, "rows": total, "series": summary, "errors": errors,
            "ephemeral": ephemeral, "h41": h41_bundle[0] if h41_bundle else None}


def run_derive(conn: sqlite3.Connection, ephemeral: dict | None = None, h41: dict | None = None) -> dict:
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
        counts["US.S4.NET_LIQ"] = derive.compute_net_liq(conn, ephemeral["US.S4.FED_ASSETS"], run_id, h41=h41)
    if "US.S2.CLAIMS" in ephemeral:
        counts["US.S2.CLAIMS"] = derive.compute_claims(conn, ephemeral["US.S2.CLAIMS"], run_id)
    if "US.S5.DOLLAR_BROAD" in ephemeral:
        counts["US.S5.DOLLAR_BROAD"] = derive.compute_dollar(conn, ephemeral["US.S5.DOLLAR_BROAD"], run_id)
    store.run_finish(conn, run_id, "ok", sum(counts.values()))
    return counts


STEP2_VINTAGE_POLICY = (
    "calendar dates from agency release files or first-seen observation; safe assumed at or after "
    "the true release where no file exists; calendar-month lookup, no interpolation; "
    "state records append-only (P-1, D-072)"
)
BASE_TRIAL = {
    "US.T1.GROWTH_SLACK": "RT-US-001",
    "US.T2.INFLATION": "RT-US-002",
    "US.T3.POLICY_LIQUIDITY": "RT-US-003",
    "US.T4.EXTERNAL": "RT-US-004",
    "US.T5.MARKET_PRICING": "RT-US-005",
    "US.D1.CURVE_REGIME": "RT-US-006",
    "US.R1.RATES": "RT-US-007",
    "US.V1.GROWTH": "RT-US-008",
    "US.V2.INFLATION": "RT-US-009",
    "US.V4.EXTERNAL": "RT-US-011",
    "US.V5.BALANCE_SHEET": "RT-US-012",
}


CODE_VERSION = "2026-12-27-step5"


def input_fingerprint(rule_id: str, rule_hash: str | None, vintage_policy: str,
                      break_policy: str, code_version: str = CODE_VERSION) -> str:
    """Identity of one rule version under one data policy. Same inputs, one trial row."""
    payload = json.dumps({
        "rule_id": rule_id, "rule_hash": rule_hash, "vintage_policy": vintage_policy,
        "break_policy": break_policy, "code_version": code_version,
    }, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


def canonical_trial(conn: sqlite3.Connection, rule_id: str, fingerprint: str,
                    rule_hash: str | None, vintage_policy: str, break_policy: str,
                    prefix: str, family: str, hypothesis: str, sample_start: str,
                    sample_end: str, notes: str) -> str:
    """Return the one trial id for this rule version and data policy. Insert only when new.

    Legacy rows without a fingerprint are adopted by the earliest matching row; the rest are
    marked 'duplicate of <canonical>' so the trial ledger counts trials, not builds (C-16).
    """
    exact = conn.execute(
        "SELECT trial_id FROM rule_trial WHERE rule_id=? AND input_fingerprint=? "
        "ORDER BY created_at, trial_id LIMIT 1", (rule_id, fingerprint)).fetchone()
    if exact:
        return exact["trial_id"]
    legacy = conn.execute(
        """SELECT trial_id FROM rule_trial
           WHERE rule_id=? AND input_fingerprint IS NULL AND config_sha256 IS ?
             AND vintage_policy=? AND break_policy=? AND supersedes IS NULL
           ORDER BY trial_id LIMIT 1""",
        (rule_id, rule_hash, vintage_policy, break_policy)).fetchone()
    if legacy:
        tid = legacy["trial_id"]
        conn.execute("UPDATE rule_trial SET input_fingerprint=? WHERE trial_id=?", (fingerprint, tid))
        conn.execute(
            """UPDATE rule_trial SET supersedes=?
               WHERE rule_id=? AND input_fingerprint IS NULL AND config_sha256 IS ?
                 AND vintage_policy=? AND break_policy=? AND trial_id<>? AND supersedes IS NULL""",
            ("duplicate of " + tid, rule_id, rule_hash, vintage_policy, break_policy, tid))
        return tid
    n = conn.execute("SELECT COUNT(*) FROM rule_trial WHERE trial_id LIKE ?", (prefix + "%",)).fetchone()[0] + 1
    tid = f"{prefix}{n}"
    conn.execute(
        """INSERT OR IGNORE INTO rule_trial (trial_id, family, target, rule_id, rule_version,
             config_sha256, hypothesis, sample_start, sample_end, vintage_policy, break_policy,
             embargo_months, metrics_json, outcome, notes, created_at, input_fingerprint)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (tid, family, "label", rule_id, rules.RULE_VERSION, rule_hash, hypothesis,
         sample_start, sample_end, vintage_policy, break_policy, 3, "{}", "evaluated",
         notes, utcnow(), fingerprint),
    )
    return tid


def record_trials(conn: sqlite3.Connection) -> dict[str, str]:
    """One rule_trial row per rule version and data policy, with vintage_policy stated."""
    by_id = {r["id"]: r for r in rules.RULES + rules.OBJECT_RULES}
    out: dict[str, str] = {}
    for rule_id, base in BASE_TRIAL.items():
        r = by_id.get(rule_id)
        sha = rules.rule_hash(r) if r else None
        fp = input_fingerprint(rule_id, sha, STEP2_VINTAGE_POLICY, "none")
        out[rule_id] = canonical_trial(
            conn, rule_id, fp, sha, STEP2_VINTAGE_POLICY, "none",
            f"{base}-P1-", "publication_dates", r["text"] if r else "",
            "2010-01-01", "2026-12-24",
            "Step 2 publication-date migration; state records append-only, no old record edited.")
    conn.commit()
    return out


STEP4_BACKFILL_POLICY = (
    "H.4.1 weekly Wednesday total assets minus reverse repo: others minus TGA backfill before "
    "2022-04-20; no rule change; Q2 yes; past sub-labels may move (step 4)"
)


def record_backfill_trial(conn: sqlite3.Connection) -> str:
    """One trial row for the net liquidity history backfill (Q2, D-072)."""
    rule_id = "US.T3.POLICY_LIQUIDITY"
    r = next((x for x in rules.RULES if x["id"] == rule_id), None)
    sha = rules.rule_hash(r) if r else None
    fp = input_fingerprint(rule_id, sha, STEP4_BACKFILL_POLICY, "none")
    tid = canonical_trial(
        conn, rule_id, fp, sha, STEP4_BACKFILL_POLICY, "none",
        "RT-US-003-P4-", "net_liquidity_backfill", r["text"] if r else "",
        "2002-12-18", "2026-12-24",
        "Step 4 H.4.1 weekly net liquidity history backfill; frozen rule unchanged.")
    conn.commit()
    return tid


def midmonth_replay(conn: sqlite3.Connection, trial_id: str, start: str = "2010-01-01",
                    end: str = "2026-12-15") -> list[str]:
    """Record mid-month inflation labels under the new trial row. Returns the as_of dates."""
    as_ofs = [f"{y:04d}-{m:02d}-15" for y in range(int(start[:4]), int(end[:4]) + 1)
              for m in range(1, 13) if start <= f"{y:04d}-{m:02d}-15" <= end]
    rules.evaluate(conn, as_ofs=as_ofs, trial_ids={"US.T2.INFLATION": trial_id},
                   record_kind="trial_replay", rule_ids={"US.T2.INFLATION"})
    return as_ofs


def run_rules(conn: sqlite3.Connection, history_start: str = "2010-01-01", net_liq_backfill: bool = False) -> dict:
    seed_trials(conn)
    trial_ids = record_trials(conn)
    if net_liq_backfill:
        trial_ids["US.T3.POLICY_LIQUIDITY"] = record_backfill_trial(conn)
    midmonth_replay(conn, trial_ids["US.T2.INFLATION"])
    records = rules.evaluate(conn, history_start, trial_ids=trial_ids)
    latest: dict[str, str] = {}
    for r in records:
        if r["as_of"] == max(x["as_of"] for x in records if x["rule_id"] == r["rule_id"]):
            latest[r["rule_id"]] = r["label"] + (f" / {r['sublabel']}" if r.get("sublabel") else "")
    bench = benchmarks.record(conn)
    obj_reports = {}
    for rule in rules.OBJECT_RULES:
        rid = rule["id"]
        if rid in benchmarks.OBJECT_TRIAL:
            obj_reports[rid] = benchmarks.record_object(conn, rid)
    for rule_id, tid in trial_ids.items():
        rep = obj_reports.get(rule_id) if rule_id in obj_reports else bench.get(rule_id)
        if rep:
            conn.execute("UPDATE rule_trial SET metrics_json=? WHERE trial_id=?",
                         (json.dumps(rep, ensure_ascii=False), tid))
    conn.commit()
    return {"records": len(records), "latest": latest, "trials": trial_ids,
            "benchmarks": {k: {"months": v.get("sample", {}).get("months"),
                               "persistence": v.get("persistence_share"),
                               "modal": v.get("modal_share")} for k, v in bench.items()},
            "object_benchmarks": {k: {"months": v.get("sample", {}).get("months"),
                                      "persistence": v.get("persistence_share"),
                                      "modal": v.get("modal_share")} for k, v in obj_reports.items()}}


def run_export(conn: sqlite3.Connection) -> dict:
    # Ledger first: the board reads the release ledger for "what came out" and "what is due".
    led = ledger.write_ledger(conn)
    out = export.export_all(conn)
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
    d = run_derive(conn, f["ephemeral"], f.get("h41"))
    r = run_rules(conn, history_start, net_liq_backfill=bool(f.get("h41")))
    e = run_export(conn)
    return {"fetch": {k: v for k, v in f.items() if k not in ("ephemeral", "h41")},
            "derive": d, "rules": r, "export": e}
