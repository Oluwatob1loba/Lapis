"""Step 8 contract: TEST-PAGE-COUNT, TEST-BOARD-MATRIX, TEST-STATES, TEST-PLAYWRIGHT on all routes.

The checkpoint: a stranger who opens the site can say what the whole desk covers and what is not built.
"""
from __future__ import annotations

import functools
import http.server
import json
import re
import sys
import threading
import tomllib
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from step8_routes import OBJECT_PATHS, PLACES, REDIRECTS, REFERENCE, ROUTES  # noqa: E402

REPO = HERE.parent
SITE = REPO / "site"
DIST = SITE / "dist"
DATA = DIST / "data"
NOT_BUILT_STEPS = {
    "us": 9, "cn": 16, "ng": 18,
    "global/oil": 19, "global/cocoa": 20, "global/btc": 21, "global/eth": 21,
}


def load(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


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
    page.wait_for_timeout(60)


# ---------------------------------------------------------------- TEST-PAGE-COUNT

def test_page_count():
    src = (SITE / "src" / "lib" / "routes.js").read_text(encoding="utf-8")
    places_block = src[src.index("export const PLACES"):src.index("export const NAV")]
    ref_block = src[src.index("export const REFERENCE"):src.index("export const OBJECTS")]
    obj_block = src[src.index("export const OBJECTS"):src.index("export const ROUTES")]
    red_block = src[src.index("export const REDIRECTS"):src.index("const BY_PATH")]

    assert re.findall(r'path: "([^"]*)"', places_block) == PLACES
    assert re.findall(r'path: "([^"]*)"', ref_block) == REFERENCE
    assert re.findall(r'path: "([^"]*)"', obj_block) == OBJECT_PATHS
    redirects = dict(re.findall(r'(\w+): "([^"]*)"', red_block))
    assert redirects == REDIRECTS
    assert len(ROUTES) == 40 and len(REDIRECTS) == 5

    # 27 object configs, one per route: live ones have data, the rest are stubs with a step and planned legs.
    cfgs = {}
    for path in sorted((REPO / "config" / "objects").glob("*.toml")):
        cfg = tomllib.loads(path.read_text(encoding="utf-8"))
        cfgs[cfg["id"]] = cfg
    assert len(cfgs) == 27
    routes = [c["route"] for c in cfgs.values()]
    assert sorted(routes) == sorted("#/" + p for p in OBJECT_PATHS)
    live = sorted(c["id"] for c in cfgs.values() if c.get("state") != "not_built")
    assert live == ["US.OBJ.INFLATION", "US.OBJ.RATES"]
    for cfg in cfgs.values():
        assert cfg["title"] and cfg["definition"] and cfg.get("place_id") in PLACES
        if cfg["id"] not in ("US.OBJ.RATES", "US.OBJ.INFLATION"):
            assert cfg["state"] == "not_built", cfg["id"]
            assert isinstance(cfg["step"], int) and cfg["step"] >= 9, cfg["id"]
            assert cfg["question1"].strip(), cfg["id"]
            assert cfg["planned_legs"], cfg["id"]

    index = load("objects/index.json")["objects"]
    assert len(index) == 27
    assert [o["route"] for o in index] == ["#/" + p for p in OBJECT_PATHS]
    assert sum(o["state"] == "live" for o in index) == 2
    assert sum(o["state"] == "not_built" for o in index) == 25
    live_map = load("objects/live.json")
    assert list(live_map) == ["US.OBJ.RATES", "US.OBJ.INFLATION"]


def test_all_routes_render(browser_page):
    page, errors, base = browser_page
    for route in ROUTES:
        errors.clear()
        wait_page(page, base, route)
        assert not errors, (route, errors)
        assert page.locator("main h1").count() == 1, route
        text = page.locator("main").inner_text().strip()
        assert text and "No page here" not in text, route
        assert "Loading..." not in text, route

    for src, dst in REDIRECTS.items():
        errors.clear()
        page.goto(f"{base}#/{src}", wait_until="networkidle")
        page.wait_for_selector("main h1", timeout=15000)
        assert page.evaluate("location.hash") == "#/" + dst, src
        assert not errors, (src, errors)

    # An address that matches nothing shows "No page here" and the menu.
    page.goto(f"{base}#/no-such-page", wait_until="networkidle")
    page.wait_for_selector("main h1", timeout=15000)
    assert page.locator("main h1").inner_text() == "No page here"
    assert page.locator(".unknown-menu a").count() >= 5


# ---------------------------------------------------------------- TEST-BOARD-MATRIX

def test_board_matrix():
    board = load("board.json")
    cols = [c["id"] for c in board["columns"]]
    assert cols == ["growth_slack", "inflation", "policy_liquidity", "external", "market_pricing"]
    assert [p["id"] for p in board["places"]] == ["us", "cn", "ng"]
    assert all(p["route"] == "#/" + p["id"] for p in board["places"])

    st = board["status"]
    assert st["places"] == 3 and st["objects_total"] == 27
    assert st["objects_live"] == 2 and st["objects_not_built"] == 25
    assert board["as_of"] and board["generated_at"]

    us = board["places"][0]
    assert [c["word"] for c in us["cells"]] == ["Expanding", "Rising", "Tightening", "Strengthening", "Range-bound"]
    assert us["cells"][2]["word2"] == "Ample"
    assert us["cells"][3]["word2"] == "High"
    for cell in us["cells"]:
        assert cell["state"] == "live" and cell["column"] in cols
        assert cell["route"].startswith("#/us/")
        for key in ("input", "value", "horizon", "since"):
            assert cell.get(key), (cell["column"], key)
        assert cell["since"].startswith("since ")
        assert cell["badges"] == []

    for place in board["places"][1:]:
        for cell in place["cells"]:
            assert cell["state"] == "not_built", (place["id"], cell["column"])
            assert cell["word"] == "Not built"
            assert cell["route"].startswith("#/" + place["id"] + "/")

    assert board["note"] == "The words come from a separate rule for each place. Open a cell to see its scale."
    assert [s["name"] for s in board["strip"]] == ["Oil", "Cocoa", "BTC", "ETH"]
    assert all(s["word"] == "Not built" for s in board["strip"])
    other = board["other_objects"]
    assert len(other) == 8
    assert {o["id"] for o in other} == {
        "US.OBJ.RATES", "US.OBJ.BALANCE_SHEET", "US.OBJ.EQUITY_ENV",
        "CN.OBJ.PROPERTY", "CN.OBJ.CROSSCHECK",
        "NG.OBJ.FISCAL", "NG.OBJ.BREAKS", "NG.OBJ.EQUITY_ENV",
    }
    assert board["came_out"] and board["due"]
    for c in board["came_out"]:
        assert c["date"] and c["release"] and c["object"] and c["route"].startswith("#/")
    for d in board["due"]:
        assert d["date"] and d["release"] and d["object"] and d["route"].startswith("#/")


def test_board_browser(browser_page):
    page, errors, base = browser_page
    wait_page(page, base, "")
    assert not errors
    rows = page.locator(".board-table tbody tr")
    assert rows.count() == 3
    assert [rows.nth(i).get_attribute("data-place") for i in range(3)] == ["us", "cn", "ng"]
    for i in range(3):
        assert rows.nth(i).locator(".bcell").count() == 5
        assert rows.nth(i).locator(".bcell a").count() == 5
    us_cells = rows.nth(0).locator(".bcell")
    for i in range(5):
        cell = us_cells.nth(i)
        assert cell.locator(".cell-word").inner_text().strip()
        assert cell.locator(".cell-input").inner_text().strip()
        assert cell.locator(".cell-since").inner_text().startswith("since ")
    for i in (1, 2):
        words = rows.nth(i).locator(".cell-word").all_inner_texts()
        assert words == ["Not built"] * 5
    assert "separate rule for each place" in page.locator(".board-note").inner_text()
    assert page.locator(".board-strip .strip-card").count() == 4
    second = page.locator(".second-screen").inner_text()
    for title in ("Other objects", "What came out in the last seven days",
                  "What is due in the next seven days"):
        assert title in second
    body = page.locator("body").inner_text().lower()
    assert "top five" not in body and "ranking" not in body

    # Word budgets: board 350, homes 400.
    board_words = len(page.locator(".board-page").inner_text().split())
    assert board_words <= 350, board_words
    for place in PLACES:
        wait_page(page, base, place)
        words = len(page.locator(".home-page").inner_text().split())
        assert words <= 400, (place, words)
        rows_home = page.locator(".home-table tbody tr")
        expected = sum(1 for o in load("objects/index.json")["objects"] if o["place_id"] == place)
        assert rows_home.count() == expected, place
        assert page.locator(".home-links .link-text li").count() >= (0 if place == "global" else 1)


# ---------------------------------------------------------------- TEST-STATES

def test_states():
    index = {o["id"]: o for o in load("objects/index.json")["objects"]}
    unbuilt = [o for o in index.values() if o["state"] == "not_built"]
    assert len(unbuilt) == 25
    for o in unbuilt:
        assert o["step"] >= 9 and o["planned_legs"] and o["question1"]
        assert o["route"].startswith("#/")
    # Steps follow the build plan by place.
    for o in unbuilt:
        if o["place_id"] == "us":
            expected = 9 if o["id"] in ("US.OBJ.GROWTH", "US.OBJ.POLICY") else 10
            assert o["step"] == expected, o["id"]
        elif o["place_id"] == "cn":
            assert o["step"] == 16, o["id"]
        elif o["place_id"] == "ng":
            assert o["step"] == 18, o["id"]
        else:
            path = o["route"][2:]
            assert o["step"] == NOT_BUILT_STEPS[path], o["id"]

    # The live object still carries its states: one missing leg, one closed series.
    obj = load("objects/US.OBJ.RATES.json")
    assert obj["state_counts"]["missing"] == 1
    closed = [l for l in obj["legs"] if l.get("closed_series")]
    assert len(closed) == 1 and closed[0]["state"] == "closed series"


def test_not_built_pages(browser_page):
    page, errors, base = browser_page
    index = {o["id"]: o for o in load("objects/index.json")["objects"]}
    samples = ["us/policy", "cn/prices", "ng/breaks", "global/cocoa"]
    for path in samples:
        errors.clear()
        wait_page(page, base, path)
        assert not errors, (path, errors)
        box = page.locator("[data-not-built]")
        assert box.count() == 1
        assert box.locator(".state-badge.notbuilt").inner_text().strip() == "Not built"
        assert box.locator(".nb-questions dt").count() == 8
        assert box.locator(".nb-questions dd").all_inner_texts() == ["Not built."] * 8
        entry = next(o for o in index.values() if o["route"] == "#/" + path)
        assert box.locator(".nb-legs li").count() == len(entry["planned_legs"])
        assert f"Build step {entry['step']}" in box.inner_text()
        assert page.locator(".object-page").count() == 0
        assert page.locator("#rule-panel").count() == 0
        page.set_viewport_size({"width": 420, "height": 900})
        page.wait_for_timeout(80)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
        page.set_viewport_size({"width": 1280, "height": 800})

    # The method page names every state in the vocabulary.
    wait_page(page, base, "method")
    text = page.locator(".method-page").inner_text()
    for name in ("Missing", "Late", "Provisional", "Short history", "Insufficient",
                 "Estimate", "Revised", "Closed series", "Not built", "Error"):
        assert name in text, name


# ---------------------------------------------------------------- TEST-PLAYWRIGHT on all routes

def test_playwright_all_routes(browser_page):
    page, errors, base = browser_page
    for route in ROUTES:
        errors.clear()
        for w, h in ((1280, 800), (420, 900)):
            page.set_viewport_size({"width": w, "height": h})
            wait_page(page, base, route)
            assert not errors, (route, w, errors)
            assert page.locator("main h1").count() == 1, (route, w)
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), (route, w)
            # Header on phone: name and one menu button; the menu opens and shows the places.
            if w == 420:
                assert page.locator(".brand").is_visible()
                assert page.locator(".menu-btn").is_visible()
                assert not page.locator("#main-menu").is_visible()
        page.set_viewport_size({"width": 1280, "height": 800})

    errors.clear()
    page.set_viewport_size({"width": 420, "height": 900})
    wait_page(page, base, "")
    page.locator(".menu-btn").click()
    assert page.locator("#main-menu").is_visible()
    assert page.locator("#main-menu a", has_text="Nigeria").is_visible()
    page.set_viewport_size({"width": 1280, "height": 800})


def test_first_load_under_300kb(browser_page):
    page, _, base = browser_page
    browser = page.context.browser
    for route in ("", "us", "us/rates", "us/inflation", "rules", "calendar", "links",
                  "sources", "export", "method", "glossary", "fork"):
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        p = ctx.new_page()
        seen: set[str] = set()
        p.on("request", lambda r: seen.add(r.url.split("/data/", 1)[1].split("?")[0])
             if "/data/" in r.url else None)
        p.goto(f"{base}#/{route}", wait_until="networkidle")
        p.wait_for_selector("main h1", timeout=15000)
        p.wait_for_timeout(150)
        ctx.close()
        total = sum((DATA / rel).stat().st_size for rel in seen)
        assert total < 300 * 1024, (route, total, sorted(seen))
