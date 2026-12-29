"""Step 9 contract: TEST-US-VECTOR-FREEZE, TEST-US-IDENTITIES, TEST-US-GAP-MONTH, inflation page suite.

Checkpoint: the US inflation page (04_US.md section 3) is a live object page whose eight lines,
dimensions and gap notes come from frozen rule US.V2.INFLATION and the store. No number is
interpolated and no missing month is filled.
"""
from __future__ import annotations

import functools
import http.server
import json
import re
import sqlite3
import threading
import tomllib
from datetime import date, timedelta
from pathlib import Path

import pytest

from desk import rules
from desk.rules import Book

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SITE = REPO / "site"
DIST = SITE / "dist"
DATA = DIST / "data"
DB = REPO / "data" / "desk.sqlite"
CFG = REPO / "config" / "objects" / "US.OBJ.INFLATION.toml"
OBJ = DATA / "objects" / "US.OBJ.INFLATION.json"

FROZEN = {
    "US.T1.GROWTH_SLACK": "f11864dc583dbf595731d41389e4770e49e987e44f10940919d11f24b094f4bc",
    "US.T2.INFLATION": "89bc49908553825aec8c3cd2ec1547c8622d71a7600fdef94d6bd48a6be12332",
    "US.T3.POLICY_LIQUIDITY": "0990aacd388a12a241e39f9be720f606d90151e87c73cca9f6fe284e0adaa739",
    "US.T4.EXTERNAL": "bf85984877ae80cc498063ac031cf00ca104b1475ff4bb74ef639c4110538f9f",
    "US.T5.MARKET_PRICING": "04db2a69734967943574c9f0b9e5dad266698873572acb8b8ba17e7fe504dc31",
    "US.R1.RATES": "0424e71f5720ec7ea86f468802b088dbbb0e00f256053dbd259b4206adfe5683",
}
VECTOR_FROZEN = {
    "US.V2.INFLATION": "84aafb35f3b4361ee61a3b8fae50804228325adcbed3949784adfe6655085aaf",
}
GAP_SENTENCE = ("October 2025 was never published, so the 12-month rate for October 2026 is blank.")


def load(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_cfg():
    return tomllib.loads(CFG.read_text(encoding="utf-8"))


def load_obj():
    return json.loads(OBJ.read_text(encoding="utf-8"))


def _db():
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _rules_by_id():
    return {r["id"]: r for r in rules.RULES + rules.OBJECT_RULES}


def _month_range(start_y, start_m, end_y, end_m, skip=()):
    out = []
    y, m = start_y, start_m
    while (y, m) <= (end_y, end_m):
        ym = f"{y:04d}-{m:02d}"
        if ym not in skip:
            out.append(ym)
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def _synthetic_book(gap: bool = False, be_shift: float = 0.0) -> Book:
    """Monthly levels for the eight inflation series plus three daily identity legs.
    With gap=True the core CPI month 2025-10 is never published."""
    full = _month_range(2024, 1, 2026, 11)
    core_months = _month_range(2024, 1, 2026, 11, skip=("2025-10",)) if gap else full

    def levels(rate: float, yms: list[str]) -> list[tuple[str, float]]:
        out, v = [], 100.0
        for ym in full:
            v *= 1.0 + rate
            if ym in yms:
                out.append((f"{ym}-01", round(v, 3)))
        return out

    series = {
        "US.S3.CPI_CORE": levels(0.0020, core_months),
        "US.S3.PCE_CORE": levels(0.0018, full),
        "US.S3.CPI_HEADLINE": levels(0.0022, full),
        "US.S3.PCE_HEADLINE": levels(0.0021, full),
        "US.S3.CPI_CORE_GOODS": levels(0.0010, full),
        "US.S3.CPI_CORE_SERVICES": levels(0.0025, full),
        "US.S3.CPI_SHELTER": levels(0.0028, full),
        "US.S3.EARNINGS": levels(0.0023, full),
        "US.S3.CPI_FOOD": levels(0.0015, full),
        "US.S3.CPI_ENERGY": levels(0.0030, full),
    }
    days, d = [], date(2025, 6, 2)
    while len(days) < 300:
        if d.weekday() < 5:
            days.append(d.isoformat())
        d += timedelta(days=1)
    series["US.S6.UST_10Y"] = [(x, 4.50) for x in days]
    series["US.S6.UST_10Y_REAL"] = [(x, 2.00) for x in days]
    series["US.S6.BREAKEVEN_10Y"] = [(x, 2.50 + be_shift) for x in days]
    b = Book.__new__(Book)
    b.rows = {sid: [(dd, dd, float(v)) for dd, v in rows] for sid, rows in series.items()}
    return b


# ---------------------------------------------------------------- TEST-US-VECTOR-FREEZE

def test_vector_freeze():
    """Every vector rule is frozen before its first state record: the trial row exists with the
    same hash, was created no later than the first record, and no trial ever carried another hash.
    The six earlier frozen rules are unchanged."""
    by_id = _rules_by_id()
    for rid, sha in FROZEN.items():
        assert rules.rule_hash(by_id[rid]) == sha, rid

    conn = _db()
    try:
        for rid, sha in VECTOR_FROZEN.items():
            rule = by_id[rid]
            assert rule["object"] is True, rid
            assert rules.rule_hash(rule) == sha, rid
            trials = {r["trial_id"]: r for r in conn.execute(
                "SELECT trial_id, family, rule_id, config_sha256, outcome, created_at "
                "FROM rule_trial WHERE rule_id=?", (rid,))}
            assert trials, rid
            assert {t["config_sha256"] for t in trials.values()} == {sha}, rid
            used = [r[0] for r in conn.execute(
                "SELECT DISTINCT trial_id FROM state_record WHERE rule_id=?", (rid,))]
            assert used, rid
            for tid in used:
                t = trials.get(tid)
                assert t is not None, (rid, tid)
                assert t["outcome"] == "evaluated", (rid, tid)
                first = conn.execute(
                    "SELECT MIN(computed_at) FROM state_record WHERE rule_id=? AND trial_id=?",
                    (rid, tid)).fetchone()[0]
                assert t["created_at"] <= first, (rid, tid, t["created_at"], first)
            # The planned trial row was written before the first evaluation.
            planned = trials.get("RT-US-009")
            assert planned is not None and planned["outcome"] == "evaluated", rid
            assert planned["created_at"] <= min(t["created_at"] for t in trials.values())
            # The rule keeps the eleven inputs named in 04_US.md section 3.
            assert set(rule["inputs"]) == {
                "US.S3.CPI_CORE", "US.S3.PCE_CORE", "US.S3.CPI_HEADLINE", "US.S3.PCE_HEADLINE",
                "US.S3.CPI_CORE_GOODS", "US.S3.CPI_CORE_SERVICES", "US.S3.CPI_SHELTER",
                "US.S3.EARNINGS", "US.S6.BREAKEVEN_10Y", "US.S6.UST_10Y", "US.S6.UST_10Y_REAL",
            }, rid
            # The exported object carries the same hash.
            obj = load_obj()
            assert obj["rule"]["id"] == rid and obj["rule"]["sha256"] == sha
    finally:
        conn.close()


# ---------------------------------------------------------------- TEST-US-IDENTITIES

def test_identities():
    """10y nominal = 10y real + 10y breakeven within 0.01, on the rates page and on the
    inflation rule. The identity is computed from the three legs, not fixed."""
    conn = _db()
    try:
        rates = load("rates.json")
        ident = rates["read"]["evidence"]["features"]["identities"]
        assert abs(ident["nominal_minus_real_minus_breakeven_pp"]) <= 0.01
        book = Book(conn)
        as_of = rates["as_of"]
        y10 = book.upto("US.S6.UST_10Y", as_of)[-1][1]
        r10 = book.upto("US.S6.UST_10Y_REAL", as_of)[-1][1]
        be = book.upto("US.S6.BREAKEVEN_10Y", as_of)[-1][1]
        assert abs(y10 - r10 - be) <= 0.01

        row = conn.execute(
            "SELECT evidence FROM state_record WHERE rule_id='US.V2.INFLATION' "
            "ORDER BY as_of DESC, computed_at DESC LIMIT 1").fetchone()
        ev = json.loads(row["evidence"])
        ident2 = ev["features"]["identities"]["breakeven_identity_pp"]
        assert ident2 is not None and abs(ident2) <= 0.01
        assert abs(ident2 - (y10 - r10 - be)) <= 0.01

        base = rules.v2_inflation(_synthetic_book(), "2026-11-30")
        assert abs(base["features"]["identities"]["breakeven_identity_pp"]) <= 0.01
        shifted = rules.v2_inflation(_synthetic_book(be_shift=0.05), "2026-11-30")
        assert abs(shifted["features"]["identities"]["breakeven_identity_pp"] - (-0.05)) < 1e-6
    finally:
        conn.close()


# ---------------------------------------------------------------- TEST-US-GAP-MONTH

def test_gap_month():
    """A month that was never published stays absent; the 12-month rate a year later is absent
    and the reason is written out. Nothing is interpolated or proxied."""
    # Helpers: missing month and the 12-month rate that needs it as a base are both absent.
    m = {f"{y}-{mo:02d}": 100.0 + 0.5 * (12 * (y - 2025) + mo)
         for y in (2025, 2026) for mo in range(1, 13)}
    del m["2025-04"]
    m = {k: v for k, v in m.items() if k <= "2026-06"}
    yoy = rules._yoy(m)
    ann = rules._ann3m(m)
    assert "2025-04" not in m and "2025-04" not in yoy and "2026-04" not in yoy
    assert "2026-03" in yoy and "2026-05" in yoy
    assert "2025-04" not in ann and "2025-07" not in ann and "2025-08" in ann

    # Synthetic book: the rule names the gap and never fills it.
    syn = _synthetic_book(gap=True)
    res = rules.v2_inflation(syn, "2026-11-30")
    assert res["label"] in ("High", "Mid", "Low")
    assert res["features"]["scalars"]["yoy_gap_note"] == GAP_SENTENCE
    ms = {d[:7]: v for d, v in syn.upto("US.S3.CPI_CORE", "2026-11-30")}
    assert "2025-10" not in ms and "2026-10" in ms
    assert "2026-10" not in rules._yoy(ms)
    no_gap = rules.v2_inflation(_synthetic_book(), "2026-11-30")
    assert no_gap["features"]["scalars"]["yoy_gap_note"] == "Both core gauges have a 12-month base."

    # Real store: October 2025 was never published; October 2026's 12-month rate is blank.
    conn = _db()
    try:
        book = Book(conn)
        as_of = "2026-12-24"
        real = rules.v2_inflation(book, as_of)
        assert real["features"]["scalars"]["yoy_gap_note"] == GAP_SENTENCE
        assert real["features"]["dimensions"]["core_cpi"]["yoy"] == 2.93
        mc = {d[:7]: v for d, v in book.upto("US.S3.CPI_CORE", as_of)}
        assert "2025-10" not in mc and "2026-10" in mc
        yoy_real = rules._yoy(mc)
        assert "2026-10" not in yoy_real and "2026-11" in yoy_real
        ann_real = rules._ann3m(mc)
        assert "2025-10" not in ann_real and "2026-01" not in ann_real
    finally:
        conn.close()

    obj = load_obj()
    q6 = next(x for x in obj["eight_lines"] if x["id"] == "q6")
    assert q6["text"].startswith(GAP_SENTENCE)
    cert = {c["label"]: c["text"] for c in obj["certainty"]}
    assert cert["disagreement"].endswith(GAP_SENTENCE)
    assert "Core CPI y/y 2.93 against core PCE y/y 3.41" in cert["disagreement"]
    dates = [row[0] for row in obj["main_chart"]["rows"]]
    assert "2025-10-01" not in dates and "2026-01-01" not in dates
    assert dates == sorted(dates) and dates[-1] == "2026-11-01"
    # Visible copy never mentions filling or estimating a missing month.
    copy = " ".join([x["text"] for x in obj["eight_lines"]]
                    + [d["value"] + " " + d["position"] for d in obj["dimensions"]]
                    + [c["text"] for c in obj["certainty"]])
    for word in ("interpolat", "estimated", "filled", "proxy"):
        assert word not in copy.lower(), word


# ---------------------------------------------------------------- page suite (static)

def test_inflation_object_page():
    cfg = load_cfg()
    obj = load_obj()
    lines = obj["eight_lines"]
    assert len(lines) == 8
    assert [x["question"] for x in lines] == [x["question"] for x in cfg["eight_lines"]]
    assert all(x["words"] <= cfg["line_words_max"] for x in lines), [x["words"] for x in lines]
    assert all(x["text"] and x["text"] == x["text"].strip() for x in lines)
    assert obj["id"] == "US.OBJ.INFLATION" and obj["route"] == "#/us/inflation"
    assert obj["trial_id"] == "RT-US-009"
    assert obj["rule"]["id"] == "US.V2.INFLATION"
    assert obj["rule"]["sha256"] == VECTOR_FROZEN["US.V2.INFLATION"]
    assert obj["benchmark"]["trial_id"] == "RT-US-009"
    assert obj["benchmark"]["sample"]["months"] >= 100

    # Shared object template, page order from 01_UIUX_SPEC.md section 2; no component is written for this object only.
    page_src = (SITE / "src" / "components" / "object" / "ObjectPage.svelte").read_text(encoding="utf-8")
    order = ["MapSection", "ObjectHeader", "EightLines", "Engines"]
    pos = [page_src.find("import " + name) for name in order]
    assert pos == sorted(pos) and all(p >= 0 for p in pos)
    for old in ("VectorStrip", "MainChart", "CrossSection", "Composition", "Links", "Certainty",
                "PricedIn", "ReadChange", "LegTable", "RulePanel"):
        assert ("import " + old) not in page_src, old
    assert [e["name"] for e in obj["engines"]] == [e["name"] for e in cfg["engines"]]
    assert [e["name"] for e in obj["engines"]] == [
        "What-if lab", "Split", "Time and revisions", "Rules", "Links", "Data"]
    for path in (SITE / "src" / "components" / "object").glob("*.svelte"):
        txt = path.read_text(encoding="utf-8")
        assert "US.V2.INFLATION" not in txt and "US.OBJ.INFLATION" not in txt, path.name
    assert not (SITE / "src" / "components" / "InflationCockpit.svelte").exists()

    # Eight dimensions, in config order, each with a word from the vector vocabulary.
    dims = obj["dimensions"]
    assert [d["key"] for d in dims] == [d["key"] for d in cfg["dimensions"]]
    assert len(dims) == 8
    for d in dims:
        assert d["word"] in ("High", "Mid", "Low"), d["key"]
        assert d["value"] and d["position"], d["key"]
        assert "of 10y" in d["position"] or "of " in d["position"], d["key"]
        assert d["as_of"], d["key"]
        assert d["status"] == "live", d["key"]
        assert [c["label"] for c in d["changes"]] == ["1m", "3m", "6m", "12m"], d["key"]
        assert d["tip"]["plain"] and d["tip"]["how_to_read"] and d["tip"]["technical"], d["key"]

    # Numbers in the eight lines are the same as the rule's dimensions and scalars.
    v = obj["values"]
    assert v["label"] == dims[0]["word"]
    assert f"{v['core_cpi_ann']}%" in lines[1]["text"] and v["core_cpi_pct"] in lines[1]["text"]
    assert v["core_pce_ann"] in lines[1]["text"] and v["core_pce_pct"] in lines[1]["text"]
    assert v["be"] in lines[6]["text"]
    assert v["change_conditions"] in lines[7]["text"]
    assert f"{v['active_flag_count']} of {v['flag_count']}" in lines[7]["text"]

    # States: 13 legs present, 3 named gaps, one provisional, nothing late or closed.
    c = obj["state_counts"]
    assert c == {"present": 16, "legs": 13, "missing": 3, "late": 0, "closed": 0, "provisional": 1}
    assert len(obj["legs"]) == 13 and len(obj["missing_legs"]) == 3
    for gap in obj["missing_legs"]:
        assert gap["reason"] and gap["supply"] and gap["leg"], gap
    assert sum(1 for l in obj["legs"] if l.get("provisional")) == 1
    assert all(not l.get("stale") and not l.get("closed_series") for l in obj["legs"])
    assert obj["auctions"] == [] and obj["auction_groups"] == []

    # Main chart: core CPI 3-month annualized, ten years, with the 20th and 80th percentile bands.
    chart = obj["main_chart"]
    assert chart["series_id"] == "US.S3.CPI_CORE" and chart["window_years"] == 10
    assert chart["p20"] is not None and chart["p80"] is not None and chart["p20"] < chart["p80"]
    assert len(chart["rows"]) > 100
    assert chart["rows"][-1][0] == "2026-11-01"

    # Cross section: component 12-month rates, nine rows, no curve svg.
    cross = obj["cross_section"]
    assert cross["row_head"] == "Component" and cross["svg"] is False
    assert len(cross["rows"]) == 9
    assert [r["tenor"] for r in cross["rows"]][:2] == ["Headline CPI", "Core CPI"]
    assert all(r["now"] is not None for r in cross["rows"])

    # Composition is a named gap: no whole and no parts until weights load.
    comp = obj["composition"]
    assert len(comp) == 1 and comp[0]["kind"] == "note"
    assert comp[0]["whole"] is None and comp[0]["parts"] == []
    assert "not loaded yet" in comp[0]["note"]

    # Links: one identity, two hypotheses, one association; no claim of cause.
    links = obj["links"]
    assert [l["id"] for l in links] == ["L1", "L2", "L3", "L4"]
    assert sum(l["kind"] == "identity" for l in links) == 1
    assert sum(l["kind"] == "hypothesis" for l in links) == 2
    assert sum(l["kind"] == "association" for l in links) == 1
    assert v["hypothesis_count"] == 2 and v["association_count"] == 1
    assert "None is proven to be a cause" in lines[4]["text"]
    assert all(l["other_label"] and l["other_value"] for l in links)

    # Certainty: the same five lines in order. Read change: seven flags, none active now.
    assert [x["label"] for x in obj["certainty"]] == [
        "freshness", "revisions", "disagreement", "breadth", "rule_record"]
    rc = obj["read_change"]
    assert [f["id"] for f in rc["flags"]] == ["F1", "F2", "F3", "F4", "F5", "F6", "F7"]
    assert rc["active_flags"] == [] and v["active_flag_count"] == 0
    assert rc["footer"].startswith("Next: ") and "2027" in rc["footer"]
    assert "not a forecast" in obj["priced_in"]["text"].lower()


# ---------------------------------------------------------------- page suite (browser)

@pytest.fixture(scope="module")
def server():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DIST))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}/index.html"
    finally:
        httpd.shutdown()
        httpd.server_close()


@pytest.fixture(scope="module")
def browser_page(server):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        yield page, errors, server
        browser.close()


def wait_page(page, base: str, route: str):
    page.goto(f"{base}#/{route}", wait_until="networkidle")
    page.wait_for_selector("main h1", timeout=15000)
    page.wait_for_timeout(80)


def test_first_screen(browser_page):
    # 01_UIUX_SPEC.md section 2: first screen is headline, map and card; the eight tiles follow.
    page, errors, base = browser_page
    wait_page(page, base, "us/inflation")
    assert not errors, errors
    assert page.locator(".map-band .headline").count() == 1
    assert page.locator(".map-frame .node").count() >= 7
    rail = page.locator(".rail").bounding_box()
    assert rail and rail["y"] < 800, rail
    assert page.locator(".eight-row").count() == 8
    page.set_viewport_size({"width": 420, "height": 900})
    page.wait_for_timeout(150)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    page.set_viewport_size({"width": 1280, "height": 800})


def test_word_budget(browser_page):
    # Replaced by card-part length limits (UI/UX spec section 6).
    page, errors, base = browser_page
    wait_page(page, base, "us/inflation")
    assert not errors, errors
    paras = page.locator(".rail p").all_inner_texts()
    assert paras and len(paras[0].split()) <= 32, paras[:2]
    assert len(paras[1].split()) <= 38, paras[:2]


def test_states_and_copy(browser_page):
    page, errors, base = browser_page
    wait_page(page, base, "us/inflation")
    assert not errors, errors
    text = page.locator(".object-page").inner_text()
    # Neutral copy: no raw keys, no "pct", no hot/cool, no em dash, no advice words.
    for bad in ("docs/", "pct", "US.S1.", "US.S2.", "US.S3.", "US.S4.", "US.S5.", "US.S6.",
                "hot and", "cool of", "—"):
        assert bad not in text.lower(), bad
    assert re.search(r"\b(should|recommend|signal)\b", text, re.I) is None
    # States are visible as words, not colours or icons alone.
    assert "13 of 16 legs present" in text or "13 of 16 legs" in text
    assert page.locator(".state-badge.missing").count() >= 1
    assert page.locator(".state-badge.provisional").count() >= 1
    # The gap month is named in the visible lines.
    assert GAP_SENTENCE in text
    # Vector table, in the shared Rules engine: eight rows, words from the vocabulary,
    # changes read as words or points.
    page.locator("#t-rules").click()
    page.locator("#e-rules table.data.vector").wait_for(timeout=10000)
    assert page.locator("table.data.vector tbody tr").count() == 8
    words = page.locator("table.data.vector tbody .state-word").all_inner_texts()
    assert len(words) == 8 and all(w.strip() in ("High", "Mid", "Low") for w in words)
    row = page.locator("table.data.vector tbody tr").nth(0).inner_text()
    assert "little changed" in row or "pp" in row
    # Split engine names the gap instead of claiming parts (weights are not stored yet).
    page.locator("#t-split").click()
    page.locator("#e-split").wait_for(timeout=10000)
    assert "weights are stored" in page.locator("#e-split").inner_text()


def test_a11y_and_clicks(browser_page):
    page, errors, base = browser_page
    wait_page(page, base, "us/inflation")
    assert not errors, errors
    assert page.locator("h1").count() == 1
    assert page.locator(".eight-row h2").count() == 8
    assert page.locator("a.skip-lines").inner_text() == "Skip to the eight lines"

    # Vector table, in the shared Rules engine.
    page.locator("#t-rules").click()
    page.locator("#e-rules table.data.vector").wait_for(timeout=10000)
    assert page.locator("table.data.vector thead th[scope='col']").count() == 9
    assert page.locator("table.data.vector tbody th[scope='row']").count() == 8
    assert "US.V2.INFLATION" in page.locator("#e-rules").inner_text()
    quote = page.locator("#e-rules blockquote").inner_text()
    assert "US inflation vector" in quote and "High at or above the 80th percentile" in quote
    assert "84aafb35f3b4361e" in page.locator("#e-rules").inner_text()

    # Eight tiles are buttons that light the map; a second press clears it.
    assert page.locator(".eight-answer").count() == 8
    page.locator(".eight-answer").nth(7).click()
    page.wait_for_timeout(120)
    assert page.locator(".eight-answer").nth(7).get_attribute("aria-pressed") == "true"
    page.locator(".eight-answer").nth(7).click()
    assert page.locator(".eight-answer").nth(7).get_attribute("aria-pressed") == "false"

    # Chart keyboard readout, window controls, table view, inside Time and revisions.
    page.locator("#t-time").click()
    page.locator("#e-time .chart-focus").wait_for(timeout=10000)
    chart = page.locator("#e-time .chart-focus")
    assert chart.get_attribute("tabindex") == "0"
    assert "Left and right arrows" in (chart.get_attribute("aria-label") or "")
    assert page.locator(".readout[aria-live='polite']").count() == 1
    chart.focus()
    before = page.locator(".readout").inner_text()
    page.keyboard.press("ArrowLeft")
    after = page.locator(".readout").inner_text()
    assert before != after
    page.locator("#e-time .ctrl", has_text="2 years").click()
    assert page.locator("#e-time .ctrl.active", has_text="2 years").count() == 1
    page.locator("button:has-text('Show as table')").click()
    assert page.locator("#main-chart table").count() == 1
    page.locator("button:has-text('Hide table')").click()
    # Revisions: the first-published line stays behind the shared engine.
    assert "First published against latest" in page.locator("#e-time").inner_text()

    # Links engine: every line on the map with reason, standing and source, filterable.
    page.locator("#t-links").click()
    page.locator("#e-links .link-list").wait_for(timeout=10000)
    assert page.locator("#e-links .link-item").count() == 13
    page.locator("#e-links .pill", has_text="Arithmetic").click()
    assert page.locator("#e-links .link-item").count() == 5
    page.locator("#e-links .pill", has_text="Theory").click()
    assert page.locator("#e-links .link-item").count() == 8
    page.locator("#e-links .link-item summary").first.click()
    links_text = page.locator("#e-links").inner_text()
    assert "When few people are looking, firms bid up pay." in links_text
    assert "What would prove it wrong" in links_text and "What can fool you" in links_text
    assert "No outside source attached" in links_text or "proposed" in links_text
    page.locator("#e-links .pill", has_text="All").click()
    assert page.locator("#e-links .link-item").count() == 13

    # Data engine: 13 legs plus 3 named gaps, group filter, state words and reasons.
    page.locator("#t-data").click()
    page.locator("#e-data table.dtable").wait_for(timeout=10000)
    assert page.locator("#e-data table.dtable tbody tr").count() == 16
    assert "16 shown of 16" in page.locator("#e-data .dctl").inner_text()
    parts = [x.strip() for x in page.locator("#e-data select option").all_inner_texts()]
    assert parts[0] == "Every group" and {"Core gauges", "Headline and components", "Wages", "Market compensation"} <= set(parts), parts
    data_text = page.locator("#e-data").inner_text()
    assert "Missing" in data_text and "Provisional" in data_text
    page.locator("#e-data select").select_option("Core gauges")
    page.wait_for_timeout(80)
    assert page.locator("#e-data table.dtable tbody tr").count() < 16


def test_neutral_colour(browser_page):
    page, errors, base = browser_page
    wait_page(page, base, "us/inflation")
    assert not errors, errors
    rgb = page.evaluate("""() => {
      const d = document.createElement('span'); d.style.color = getComputedStyle(document.documentElement).getPropertyValue('--ink').trim();
      document.body.appendChild(d); const v = getComputedStyle(d).color; d.remove(); return v;
    }""")
    colours = page.locator(".state-word, .chip, .state-badge, .late-badge, .tile-label .lab").evaluate_all(
        "els => els.map(e => getComputedStyle(e).color)")
    assert colours and all(c == rgb for c in colours), set(colours)


def test_first_load_under_300kb(browser_page, server):
    page, _, base = browser_page
    browser = page.context.browser
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})
    p = ctx.new_page()
    seen: set[str] = set()
    p.on("request", lambda r: seen.add(r.url.split("/data/", 1)[1].split("?")[0])
         if "/data/" in r.url else None)
    p.goto(f"{base}#/us/inflation", wait_until="networkidle")
    p.wait_for_selector("main h1", timeout=15000)
    p.wait_for_timeout(150)
    ctx.close()
    assert "objects/US.OBJ.INFLATION.json" in seen
    total = sum((DATA / rel).stat().st_size for rel in seen)
    assert total < 300 * 1024, (total, sorted(seen))
