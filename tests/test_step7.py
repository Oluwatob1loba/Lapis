"""Step 7 contract: TEST-OBJECT-PAGE, TEST-FIRST-SCREEN, TEST-WORD-BUDGET, TEST-STATES,
TEST-RP-A11Y, TEST-RP-CLICKS, TEST-NEUTRAL-COLOUR, TEST-PLAYWRIGHT.
"""
from __future__ import annotations

import functools
import http.server
import json
import re
import threading
import tomllib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SITE = REPO / "site"
DIST = SITE / "dist"
CFG = REPO / "config" / "objects" / "US.OBJ.RATES.toml"
OBJ = DIST / "data" / "objects" / "US.OBJ.RATES.json"


@pytest.fixture(scope="module")
def browser_page():
    from playwright.sync_api import sync_playwright

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DIST))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{port}/index.html#/rates")
            page.locator(".object-page").wait_for(timeout=15000)
            yield page, errors
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()


def load_cfg():
    return tomllib.loads(CFG.read_text(encoding="utf-8"))


def load_obj():
    return json.loads(OBJ.read_text(encoding="utf-8"))


def test_object_page():
    cfg = load_cfg()
    obj = load_obj()
    lines = obj["eight_lines"]
    assert len(lines) == 8
    assert [x["question"] for x in lines] == [x["question"] for x in cfg["eight_lines"]]
    assert all(x["words"] <= cfg["line_words_max"] for x in lines), [x["words"] for x in lines]
    assert all(x["text"] == x["text"].strip() for x in lines)
    # Page order from 01_UIUX_SPEC.md section 2, rendered by one shared ObjectPage:
    # map and card, headline, eight tiles, engines. The old blocks live inside the engines now.
    page_src = (SITE / "src" / "components" / "object" / "ObjectPage.svelte").read_text(encoding="utf-8")
    order = ["MapSection", "ObjectHeader", "EightLines", "Engines"]
    pos = [page_src.find("import " + name) for name in order]
    assert pos == sorted(pos) and all(p >= 0 for p in pos)
    for old in ("VectorStrip", "MainChart", "CrossSection", "Composition", "Links", "Certainty",
                "PricedIn", "ReadChange", "LegTable", "RulePanel"):
        assert ("import " + old) not in page_src, old
    assert [e["name"] for e in obj["engines"]] == [e["name"] for e in cfg["engines"]]
    # No component in the shared folder is written for one object only.
    for path in (SITE / "src" / "components" / "object").glob("*.svelte"):
        txt = path.read_text(encoding="utf-8")
        assert "US.S6." not in txt and "US.R1.RATES" not in txt, path.name
    # Same numbers as rates.json.
    rates = json.loads((DIST / "data" / "rates.json").read_text(encoding="utf-8"))
    f = rates["read"]["evidence"]["features"]["dimensions"]
    assert f"{f['level']['value']:.2f}%" in lines[1]["text"]
    assert f"{f['level']['percentile']:.1f}th percentile of 10 years" in lines[1]["text"]
    assert f"{f['real']['value']:.2f}%" in lines[3]["text"]
    assert f"{f['breakeven']['value']:.2f}%" in lines[3]["text"]
    assert obj["main_chart"]["window_years"] == 10
    assert obj["main_chart"]["p20"] is not None and obj["main_chart"]["p80"] is not None
    assert not (SITE / "src" / "components" / "RatesComplex.svelte").exists()


def test_first_screen(browser_page):
    # 01_UIUX_SPEC.md section 2: first screen is headline, map and card; the eight tiles follow.
    page, errors = browser_page
    assert not errors, errors
    assert page.locator(".map-band .headline").count() == 1
    assert page.locator(".map-frame .node").count() >= 7
    rail = page.locator(".rail").bounding_box()
    assert rail and rail["y"] < 800, rail
    assert page.locator(".eight-row").count() == 8
    page.set_viewport_size({"width": 420, "height": 900})
    page.wait_for_timeout(150)
    head = page.locator(".obj-header").bounding_box()
    assert head and head["y"] < 2400
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    page.set_viewport_size({"width": 1280, "height": 800})


def test_word_budget(browser_page):
    # Replaced by card-part length limits (UI/UX spec section 6).
    page, _ = browser_page
    paras = page.locator(".rail p").all_inner_texts()
    assert paras and len(paras[0].split()) <= 32, paras[:2]
    assert len(paras[1].split()) <= 38, paras[:2]


def test_states():
    obj = load_obj()
    c = obj["state_counts"]
    assert c["legs"] == 40 and c["missing"] == 1 and c["late"] == 0
    closed = [l for l in obj["legs"] if l.get("closed_series")]
    assert len(closed) == 1 and closed[0]["state"] == "closed series" and closed[0]["stale"] is False
    gap = obj["missing_legs"][0]
    assert gap["reason"] and gap["supply"]
    expected = [l["next_release_expected"] for l in obj["legs"] if l.get("next_release_expected")]
    assert expected and all(d > obj["as_of"] for d in expected)
    assert all("2026-12-25" not in d for d in expected)
    assert len(obj["certainty"]) == 5
    assert len(obj["auction_groups"]) == 3


def test_rp_a11y(browser_page):
    page, _ = browser_page
    assert page.locator("h1").count() == 1
    assert page.locator(".eight-row h2").count() == 8
    assert page.locator("a.skip-lines").inner_text() == "Skip to the eight lines"

    # The tab frame: six tabs on rates, arrow keys move, the chosen tab is in the address.
    tabs = page.locator(".tabs [role='tab']")
    assert tabs.count() == 6
    assert page.locator(".tabs [role='tab'][aria-selected='true']").count() == 1

    # Step 8c: the vector table lives in the shared Rules engine.
    page.locator("#t-rules").click()
    page.locator("#e-rules table.data.vector").wait_for(timeout=10000)
    assert page.locator("table.data.vector thead th[scope='col']").count() == 9
    assert page.locator("table.data.vector tbody th[scope='row']").count() == 8

    # The drawing is hidden from screen readers; the readout, slider and table carry the numbers.
    page.locator("#t-curve").click()
    page.locator("#e-curve .curve-svg").wait_for(timeout=10000)
    assert page.locator("#e-curve .curve-svg").get_attribute("aria-hidden") == "true"
    assert page.locator("#e-curve .readout[aria-live='polite']").count() == 1
    assert page.locator("#e-curve input[type='range']").count() == 1
    assert page.locator("#e-curve details summary", has_text="Show the curve as a table").count() == 1

    # Focus is always visible on a button (keyboard focus).
    btn = page.locator("#e-curve .pill").first
    btn.focus()
    page.keyboard.press("Tab")
    page.keyboard.press("Shift+Tab")
    outline = page.evaluate("""() => {
      const e = document.activeElement; const s = getComputedStyle(e);
      return [s.outlineWidth, s.outlineStyle];
    }""")
    assert outline == ["2px", "solid"]


def test_rp_clicks(browser_page):
    page, _ = browser_page
    # Eight tiles are buttons that light the map; a second press clears it.
    answers = page.locator(".eight-answer")
    assert answers.count() == 8
    answers.nth(7).click()
    page.wait_for_timeout(120)
    assert answers.nth(7).get_attribute("aria-pressed") == "true"
    assert page.locator(".map-frame .node.lit").count() >= 1
    answers.nth(7).click()
    assert answers.nth(7).get_attribute("aria-pressed") == "false"
    assert page.locator(".map-frame .node.lit").count() == 0

    # Curve engine: a jump pill and the date slider both move the chosen week.
    page.locator("#t-curve").click()
    page.locator("#e-curve .curve-svg").wait_for(timeout=10000)
    first = page.locator("#e-curve .sl output").inner_text()
    page.locator("#e-curve .pill", has_text="3 months ago").click()
    second = page.locator("#e-curve .sl output").inner_text()
    assert first != second
    page.locator("#e-curve input[type='range']").evaluate(
        "e => { e.value = 0; e.dispatchEvent(new Event('input', { bubbles: true })); }")
    third = page.locator("#e-curve .sl output").inner_text()
    assert third != second
    assert "Then, the 10-year was" in page.locator("#e-curve").inner_text()

    # Data engine: every leg plus the named gap, search and group filter, auctions behind a summary.
    page.locator("#t-data").click()
    page.locator("#e-data table.dtable").wait_for(timeout=10000)
    rows = page.locator("#e-data table.dtable tbody tr")
    assert rows.count() == 41
    assert "41 shown of 41" in page.locator("#e-data .dctl").inner_text()
    page.locator("#e-data input[type='search']").fill("10-year")
    page.wait_for_timeout(80)
    assert 0 < rows.count() < 41
    page.locator("#e-data input[type='search']").fill("")
    page.locator("#e-data select").select_option("Curve")
    page.wait_for_timeout(80)
    assert 0 < rows.count() < 41
    page.locator("#e-data select").select_option("")
    auction_summary = page.locator("#e-data details summary", has_text="Treasury auctions")
    auction_summary.wait_for(timeout=8000)
    auction_summary.click()
    auction_text = page.locator("#e-data details").inner_text()
    for group in ("Nominal", "Inflation-protected", "Floating"):
        assert group in auction_text, group
    assert page.locator("#e-data details table.data tbody tr").count() == 90

    # Rules engine: the frozen rule quote and the record beside chance.
    page.locator("#t-rules").click()
    page.locator("#e-rules table.data.vector").wait_for(timeout=10000)
    assert "10y nominal percentile" in page.locator("#e-rules blockquote").inner_text()
    assert "Describes how labels behaved. It is not a forecast score." in page.locator("#e-rules").inner_text()
    page.locator("[data-help-strip] button").click()
    assert page.locator("[data-help-strip]").count() == 0


def test_neutral_colour(browser_page):
    page, _ = browser_page
    page.locator("#t-rules").click()
    page.locator("#e-rules table.data.vector").wait_for(timeout=10000)
    ink = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--ink').trim()")
    rgb = page.evaluate("""() => {
      const d = document.createElement('span'); d.style.color = getComputedStyle(document.documentElement).getPropertyValue('--ink').trim();
      document.body.appendChild(d); const v = getComputedStyle(d).color; d.remove(); return v;
    }""")
    assert ink == "#10233d"
    colours = page.locator(".state-word, .chip, .state-badge, .late-badge, .tile-label .lab").evaluate_all(
        "els => els.map(e => getComputedStyle(e).color)")
    assert colours and all(c == rgb for c in colours), set(colours)


def test_playwright():
    pkg = json.loads((SITE / "package.json").read_text(encoding="utf-8"))
    assert "@playwright/test" in pkg["devDependencies"]
    spec = SITE / "tests" / "object.spec.js"
    assert spec.exists()
    text = spec.read_text(encoding="utf-8")
    for name in ("eight lines", "word budget", "table view", "keyboard", "auction groups"):
        assert name in text
