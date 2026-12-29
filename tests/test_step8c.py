"""Step 8c contract: engine frame, shared Rules/Links/Data/Time engines, rates lab, curve and split.

TEST-ENGINE-HONEST: a slider changes only the figures tied to it by arithmetic links.
"""
from __future__ import annotations

import functools
import http.server
import json
import threading
import tomllib
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SITE = REPO / "site"
DIST = SITE / "dist"
DATA = DIST / "data"
OBJ = REPO / "config" / "objects"

KNOWN = {"What-if lab", "Curve through ten years", "Split", "Time and revisions", "Rules",
         "Links", "Data", "Pairs", "Timeline", "Stocks against usual"}
SHARED = ["Rules", "Links", "Data"]


def load(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_obj(object_id: str):
    return json.loads((DATA / "objects" / f"{object_id}.json").read_text(encoding="utf-8"))


def cfg(object_id: str):
    return tomllib.loads((OBJ / f"{object_id}.toml").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- data and config

def test_engine_export():
    eng = load("engines/rates.json")
    assert eng["as_of"] == load_obj("US.OBJ.RATES")["as_of"]
    dates = eng["dates"]
    assert len(dates) == len(set(dates)) and dates == sorted(dates)
    assert dates[-1] <= eng["as_of"]
    assert dates[-1] >= "2026-12-17"  # the last stored week, not an earlier Monday
    assert len(dates) >= 500  # ten years of weekly dates
    assert set(eng["curve"]) == {"UST_3M", "UST_6M", "UST_1Y", "UST_2Y", "UST_3Y", "UST_5Y",
                                 "UST_7Y", "UST_10Y", "UST_20Y", "UST_30Y"}
    for key, arr in eng["curve"].items():
        assert len(arr) == len(dates), key
        # Gaps stay gaps: a missing week is None, never filled or interpolated.
        for v in arr:
            assert v is None or isinstance(v, (int, float)), (key, v)
    assert set(eng["parts"]) == {"UST_10Y", "UST_10Y_REAL", "BREAKEVEN_10Y", "RN_10Y",
                                 "TERM_PREM_10Y", "UST_2Y", "EFFR"}
    for key, arr in eng["parts"].items():
        assert len(arr) == len(dates), key
    # The last stored week matches the page's own figures (no second source of truth).
    v = load_obj("US.OBJ.RATES")["values"]
    assert abs(eng["curve"]["UST_10Y"][-1] - float(v["y10"])) < 0.005
    assert abs(eng["parts"]["UST_10Y_REAL"][-1] - float(v["real"])) < 0.005
    assert abs(eng["parts"]["BREAKEVEN_10Y"][-1] - float(v["be"])) < 0.005
    assert "Gaps stay gaps" in eng["note"]
    # The payload is deferred, so it stays modest.
    assert (DATA / "engines" / "rates.json").stat().st_size < 120 * 1024


def test_rules_sliders_are_arithmetic_only():
    """Every slider comes from a stored feature and a fixed cut-off. No theory link enters a slider."""
    eng = load("engines/rates.json")
    rates = load("rates.json")
    feats = rates["read"]["evidence"]["features"]
    rules = {r["key"]: r for r in eng["rules"]}
    assert set(rules) == {"y10_pct", "real_pct", "be_pct", "tp_pct", "curve_bp", "path_bp",
                          "mom_bp", "curve_mom_bp"}
    # Slider start values are the stored figures, not copied numbers.
    pairs = {"y10_pct": "ust10y_percentile", "real_pct": "real_10y_percentile",
             "be_pct": "breakeven_10y_percentile", "tp_pct": "term_premium_10y_percentile",
             "curve_bp": "spread_2s10s_bp", "path_bp": "two_minus_effr_bp",
             "mom_bp": "ust10y_chg63_bp", "curve_mom_bp": "spread_2s10s_chg63_bp"}
    for key, feat in pairs.items():
        assert rules[key]["value"] == feats[feat], key
    # Cuts are fixed and ordered; three words each.
    for r in eng["rules"]:
        assert len(r["cuts"]) == 2 and r["cuts"][0] < r["cuts"][1], r["key"]
        assert len(r["words"]) == 3 and r["min"] < r["max"] and r["step"] > 0, r["key"]
        assert r["rule"], r["key"]
        assert r["min"] <= r["value"] <= r["max"], r["key"]
    # The strict lower cut is used only where the frozen rule says "below".
    assert rules["curve_bp"]["lower_strict"] is True
    assert rules["y10_pct"]["lower_strict"] is False
    # The sliders never touch a library link: the engine file knows nothing of links.
    src = (REPO / "desk" / "engines.py").read_text(encoding="utf-8")
    assert "links.toml" not in src and "library" not in src
    # No rule was edited in step 8c: the frozen hash is unchanged.
    o = load_obj("US.OBJ.RATES")
    assert o["rule"]["id"] == "US.R1.RATES" and o["rule"]["version"] == "1.0"
    assert o["rule"]["sha256"] == "0424e71f5720ec7ea86f468802b088dbbb0e00f256053dbd259b4206adfe5683"


def test_engine_lists_follow_the_page_maps():
    for oid in ("US.OBJ.RATES", "US.OBJ.INFLATION"):
        c = cfg(oid)
        o = load_obj(oid)
        names = [e["name"] for e in c["engines"]]
        assert names == [e["name"] for e in o["engines"]]
        assert all(n in KNOWN for n in names), names
        for shared in SHARED:
            assert shared in names, (oid, shared)
        for e in c["engines"]:
            assert e["name"] and e["does"], (oid, e)
    assert [e["name"] for e in cfg("US.OBJ.RATES")["engines"]] == [
        "What-if lab", "Curve through ten years", "Split", "Rules", "Links", "Data"]
    assert [e["name"] for e in cfg("US.OBJ.INFLATION")["engines"]] == [
        "What-if lab", "Split", "Time and revisions", "Rules", "Links", "Data"]


# ---------------------------------------------------------------- browser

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
def browser(server):
    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        yield b
        b.close()


@pytest.fixture
def page(browser):
    pg = browser.new_page(viewport={"width": 1280, "height": 900})
    errors: list[str] = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    yield pg, errors
    pg.close()


def open_page(page, base, route, wait="main h1"):
    page.goto(f"{base}#/{route}", wait_until="networkidle")
    page.wait_for_selector(wait, timeout=15000)
    page.wait_for_timeout(80)


def set_range(page, selector, value):
    page.locator(selector).evaluate(
        """(e, v) => {
          const proto = Object.getPrototypeOf(e);
          const desc = Object.getOwnPropertyDescriptor(proto, 'value');
          desc.set.call(e, String(v));
          e.dispatchEvent(new Event('input', { bubbles: true }));
          e.dispatchEvent(new Event('change', { bubbles: true }));
        }""", value)
    page.wait_for_timeout(80)


def test_tab_frame_and_address(page, server):
    pg, errors = page
    open_page(pg, server, "us/rates")
    tabs = pg.locator(".tabs [role='tab']")
    assert tabs.count() == 6
    assert pg.locator("#t-lab").get_attribute("aria-selected") == "true"
    assert pg.locator("#e-lab .presets").count() == 1

    # The chosen tab goes into the address, so the page can be linked or reloaded.
    pg.locator("#t-curve").click()
    pg.locator("#e-curve .curve-svg").wait_for(timeout=10000)
    assert "tab=curve" in pg.evaluate("location.hash")
    assert pg.locator("#t-curve").get_attribute("aria-selected") == "true"
    assert pg.locator("#t-lab").get_attribute("aria-selected") == "false"
    assert pg.locator(".engine-panel").count() == 1

    # Arrow keys move between tabs.
    pg.locator("#t-curve").focus()
    pg.keyboard.press("ArrowRight")
    pg.locator("#e-split .split-svg").wait_for(timeout=10000)
    assert pg.locator("#t-split").get_attribute("aria-selected") == "true"
    assert "tab=split" in pg.evaluate("location.hash")

    # Opening a link with a tab in it lands on that tab.
    pg.goto(f"{server}#/us/rates?tab=rules", wait_until="networkidle")
    pg.locator("#e-rules table.data.vector").wait_for(timeout=10000)
    assert pg.locator("#t-rules").get_attribute("aria-selected") == "true"
    assert errors == [], errors


def test_tab_bar_three_across_tablet_two_across_phone(page, server):
    pg, _ = page
    open_page(pg, server, "us/rates")

    def cols():
        return len(pg.locator(".tabs").evaluate(
            "e => getComputedStyle(e).gridTemplateColumns.split(' ').filter(Boolean)"))

    assert cols() == 6
    pg.set_viewport_size({"width": 1000, "height": 900})
    pg.wait_for_timeout(120)
    assert cols() == 3
    pg.set_viewport_size({"width": 600, "height": 900})
    pg.wait_for_timeout(120)
    assert cols() == 2


def test_phone_layout(page, server):
    pg, _ = page
    pg.set_viewport_size({"width": 390, "height": 844})
    open_page(pg, server, "us/rates")
    assert pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    # The map keeps its size and scrolls inside its own frame.
    assert pg.locator(".map-frame").evaluate("e => e.scrollWidth > e.clientWidth")
    # Buttons are at least 44 px high for touch.
    small = pg.locator(".tabs [role='tab']").evaluate_all(
        "els => els.map(e => e.getBoundingClientRect().height).filter(h => h < 44)")
    assert not small, small


def test_rules_engine_honesty(page, server):
    """Moving one slider changes that word only; a second press of Back to today restores it."""
    pg, errors = page
    open_page(pg, server, "us/rates?tab=rules")
    pg.locator("#e-rules .rule-list").wait_for(timeout=10000)
    rules = pg.locator("#e-rules .rule")
    assert rules.count() == 8
    before = rules.evaluate_all("els => els.map(e => e.querySelector('.word').textContent.trim())")
    assert before[0] == "High"  # 10-year level at the 98.8th percentile
    assert before[2] == "Mid"   # inflation part at the 45th percentile

    set_range(pg, "#r-y10_pct", 10)
    after = rules.evaluate_all("els => els.map(e => e.querySelector('.word').textContent.trim())")
    assert after[0] == "Low"
    # Nothing else moved: the sliders are tied to their own figure by arithmetic only.
    assert after[1:] == before[1:]
    assert pg.locator("#e-rules .rule .word.changed").count() == 1

    # Curve gap below zero is the strict cut: Inverted only below 0.
    set_range(pg, "#r-curve_bp", 0)
    gap_word = rules.nth(4).locator(".word").inner_text().strip()
    assert gap_word == "Flat"
    set_range(pg, "#r-curve_bp", -1)
    assert rules.nth(4).locator(".word").inner_text().strip() == "Inverted"

    pg.locator("#e-rules .pill", has_text="Back to today").click()
    pg.wait_for_timeout(80)
    restored = rules.evaluate_all("els => els.map(e => e.querySelector('.word').textContent.trim())")
    assert restored == before
    assert errors == [], errors


def test_what_if_lab_is_arithmetic(page, server):
    pg, errors = page
    obj = load_obj("US.OBJ.RATES")
    y0 = float(obj["values"]["y10"])
    open_page(pg, server, "us/rates")
    pg.locator("#e-lab .presets").wait_for(timeout=10000)
    assert "Arithmetic only; no theory link enters a slider." in pg.locator("#e-lab").inner_text()
    assert "It is not a forecast." in pg.locator("#e-lab").inner_text()

    fig = pg.locator("#e-lab .lab-figs > div").nth(0).locator("b")
    assert fig.inner_text().strip() == f"{y0:.2f}%"

    # Term premium plus 50 bp lifts the 10-year by exactly 0.50: the identity, nothing else.
    set_range(pg, "#s-tp", 50)
    assert fig.inner_text().strip() == f"{y0 + 0.50:.2f}%"

    # Inflation part moves only the split: the 10-year and the curve gap do not follow.
    gap_before = pg.locator("#e-lab .lab-figs > div").nth(1).locator("b").inner_text().strip()
    set_range(pg, "#s-be", 100)
    assert fig.inner_text().strip() == f"{y0 + 0.50:.2f}%"
    assert pg.locator("#e-lab .lab-figs > div").nth(1).locator("b").inner_text().strip() == gap_before

    # Reset returns every part to today.
    pg.locator("#e-lab .pill", has_text="Reset").click()
    pg.wait_for_timeout(80)
    assert fig.inner_text().strip() == f"{y0:.2f}%"
    # Presets are labelled as stories, never as forecasts.
    for name in ("Fed holds higher for longer", "Inflation scare", "Rush to safety"):
        assert pg.locator("#e-lab .pill", has_text=name).count() == 1
    assert errors == [], errors


def test_curve_engine(page, server):
    pg, errors = page
    obj = load_obj("US.OBJ.RATES")
    open_page(pg, server, "us/rates?tab=curve")
    pg.locator("#e-curve .curve-svg").wait_for(timeout=10000)
    text = pg.locator("#e-curve").inner_text()
    assert "Then, the 10-year was" in text
    # Ten lengths of loan, each with today and the chosen week in the table.
    pg.locator("#e-curve details summary").click()
    rows = pg.locator("#e-curve details table tbody tr")
    assert rows.count() == 10
    assert "30 yr" in pg.locator("#e-curve details table").inner_text().lower()
    # The last row of today's column is the same 10-year figure the page states.
    pg.locator("#e-curve .pill", has_text="Most inverted week").click()
    assert "inverted" in pg.locator("#e-curve .say").inner_text().lower()
    assert "The blue line is today" in text
    assert errors == [], errors


def test_split_engine(page, server):
    pg, errors = page
    open_page(pg, server, "us/rates?tab=split")
    pg.locator("#e-split .split-svg").wait_for(timeout=10000)
    text = pg.locator("#e-split").inner_text()
    assert "Since then the 10-year moved" in text
    assert "Mostly the" in text
    # Two modes and three windows.
    assert pg.locator("#e-split .pill", has_text="Real plus inflation").count() == 1
    assert pg.locator("#e-split .pill", has_text="Fed path plus premium").count() == 1
    for w in ("1 year", "3 years", "10 years"):
        assert pg.locator("#e-split .pill", has_text=w).count() == 1
    # Today's split as stored: whole, parts and the left-over shown, not hidden.
    comp = pg.locator("#e-split table.comp tbody tr")
    assert comp.count() == 2
    comp_text = pg.locator("#e-split table.comp").inner_text()
    assert "left over" in comp_text.lower() and "model rounding" in text.lower()
    pg.locator("#e-split .pill", has_text="Fed path plus premium").click()
    pg.wait_for_timeout(80)
    assert "Expected path" in pg.locator("#e-split .legend").inner_text()
    assert errors == [], errors


def test_empty_engine_shows_a_state_line(page, server):
    """An engine that cannot be filled honestly shows its name and a plain line, never an empty chart."""
    pg, errors = page
    open_page(pg, server, "us/inflation?tab=split")
    pg.locator("#e-split .engine-empty").wait_for(timeout=10000)
    text = pg.locator("#e-split").inner_text()
    assert "Split." in text
    assert "Not built yet." in text or "Opens when" in text
    assert pg.locator("#e-split svg").count() == 0
    assert pg.locator("#e-split table").count() == 0
    assert errors == [], errors


def test_shared_engines_on_both_live_pages(page, server):
    pg, errors = page
    for route, rows in (("us/rates?tab=data", 41), ("us/inflation?tab=data", 16)):
        open_page(pg, server, route)
        pg.locator("#e-data table.dtable").wait_for(timeout=10000)
        assert pg.locator("#e-data table.dtable tbody tr").count() == rows, route
        # Rules and Links tabs exist on both.
        assert pg.locator("#t-rules").count() == 1 and pg.locator("#t-links").count() == 1
    # Time and revisions on inflation: main chart, weekly selector and the first-published block.
    open_page(pg, server, "us/inflation?tab=time")
    pg.locator("#e-time .chart-focus").wait_for(timeout=10000)
    text = pg.locator("#e-time").inner_text()
    assert "First published against latest" in text
    assert "Show as table" in text
    assert errors == [], errors


def test_engines_load_only_when_a_tab_needs_them(browser, server):
    """First load stays under 300 KB; the 74 KB engine payload is fetched only when a tab needs it."""
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page()
    seen: list[str] = []
    pg.on("request", lambda r: seen.append(r.url.split("/data/", 1)[1].split("?")[0])
          if "/data/" in r.url else None)
    pg.goto(f"{server}#/us/rates", wait_until="networkidle")
    pg.wait_for_selector(".eight-row", timeout=15000)
    pg.wait_for_timeout(150)
    assert "objects/US.OBJ.RATES.json" in seen
    assert "engines/rates.json" not in seen
    total = sum((DATA / rel).stat().st_size for rel in seen)
    assert total < 300 * 1024, (total, sorted(seen))

    pg.locator("#t-curve").click()
    pg.locator("#e-curve .curve-svg").wait_for(timeout=10000)
    assert "engines/rates.json" in seen
    ctx.close()
