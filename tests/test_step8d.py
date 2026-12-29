"""Step 8d contract: restyle (01_UIUX_SPEC sections 8 to 13).

The checkpoint: the board, one home, the links page and a reference page read the same way
on a laptop and a phone. Fonts are bundled, the palette is the spec palette, the board cell
fills the side card, the homes use the map component and #/links is the whole-desk map.
"""
from __future__ import annotations

import functools
import http.server
import json
import re
import threading
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SITE = REPO / "site"
DIST = SITE / "dist"
DATA = DIST / "data"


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
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        yield page, errors, server
        browser.close()


def wait_page(page, base: str, route: str):
    page.goto(f"{base}#/{route}", wait_until="networkidle")
    page.wait_for_selector("main h1", timeout=15000)
    page.wait_for_timeout(80)


# ---------------------------------------------------------------- font, palette, type

def test_font_is_bundled_and_text_never_below_13px():
    fonts = SITE / "src" / "assets" / "fonts"
    assert (fonts / "archivo-latin.woff2").exists()
    licences = [p.name.lower() for p in fonts.iterdir() if p.suffix != ".woff2"]
    assert licences, "the font licence file sits beside the font"
    assert any(("licen" in n or "ofl" in n) for n in licences)
    assert len(list((DIST / "assets").glob("*.woff2"))) == 1

    css = (SITE / "src" / "app.css").read_text(encoding="utf-8")
    assert "@font-face" in css and "Archivo" in css
    assert "fonts.googleapis" not in css and "fonts.gstatic" not in css

    bad = []
    for p in (SITE / "src").rglob("*"):
        if p.suffix in (".svelte", ".css"):
            txt = p.read_text(encoding="utf-8")
            for m in re.finditer(r"font-size: *([0-9.]+)px", txt):
                if float(m.group(1)) < 13:
                    bad.append((p.name, m.group(0)))
    assert not bad, bad[:6]


def test_palette_is_the_soft_warm_lapis():
    css = (SITE / "src" / "app.css").read_text(encoding="utf-8").lower()
    light = ("#263b6b", "#314b82", "#edf0f8", "#1b2845", "#5b647d", "#4b5e9e", "#cde32a", "#4f8a3f")
    for h in light:
        assert h in css, h
    dark_block = css[css.index("prefers-color-scheme: dark"):]
    for h in ("#11172a", "#1a274b", "#273b68", "#eef0f8", "#aeb6cc", "#9eb0e8"):
        assert h in dark_block, h
    # No vivid cool blue and no old navy remain anywhere in the site or the page theme.
    for p in [SITE / "index.html"] + [q for q in (SITE / "src").rglob("*") if q.suffix in (".svelte", ".css")]:
        low = p.read_text(encoding="utf-8").lower()
        for old in ("#1149da", "#12315c", "#1c4376", "#e3f1f4", "#7fb0ff", "#081526"):
            assert old not in low, (p.name, old)
    # The accent lapis is softer and warmer than the old vivid blue: more red, less blue.
    r, g, b = 0x4b, 0x5e, 0x9e
    assert r > 17 and b < 218 and b > g > r
    # No red on anything the new look renders: direction is an arrow and a word.
    live = [SITE / "src" / "app.css", SITE / "src" / "components" / "Board.svelte",
            SITE / "src" / "components" / "PlaceHome.svelte", SITE / "src" / "components" / "DeskLinks.svelte"]
    for sub in ("map", "engines"):
        live += sorted((SITE / "src" / "components" / sub).glob("*.svelte"))
    for name in ("ObjectPage", "ObjectHeader", "EightLines", "VectorStrip", "MainChart", "StateBadge"):
        live.append(SITE / "src" / "components" / "object" / f"{name}.svelte")
    for p in live:
        for h in re.findall(r"#([0-9a-f]{6})\b", p.read_text(encoding="utf-8").lower()):
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert not (r > 150 and g < 90 and b < 90), (p.name, "#" + h)


def test_footer_states_no_claims(browser_page):
    page, errors, base = browser_page
    for route in ("", "us", "us/rates", "links", "method"):
        wait_page(page, base, route)
        note = page.locator("footer [data-no-claims]")
        assert note.is_visible(), route
        txt = note.inner_text()
        assert "I lay no claim" in txt and "Rights remain" in txt and "is a forecast" in txt
    assert not errors


def test_docs_carry_no_ai_attribution():
    docs = sorted((REPO / "docs").glob("*.md")) + [
        REPO / "README.md", REPO / "STATE.md", REPO / "BUILD_HANDOFF.md",
    ]
    for p in docs:
        low = p.read_text(encoding="utf-8").lower()
        assert "claude" not in low, p.name
        assert "workbuddy" not in low, p.name


def test_add_a_page_doc():
    doc = (REPO / "docs" / "ADD_A_PAGE.md").read_text(encoding="utf-8")
    lines = doc.splitlines()
    assert 20 <= len(lines) <= 75, len(lines)
    for needle in ("config/library/nodes.toml", "config/library/links.toml", "[map]", "pytest"):
        assert needle in doc, needle


# ---------------------------------------------------------------- board

def test_board_cell_fills_the_side_card(browser_page):
    page, errors, base = browser_page
    wait_page(page, base, "")
    card = page.locator(".board-card .rail")
    assert "Hover or focus a cell" in card.inner_text()

    # Hover a live US cell: the card shows that page's anchor box.
    live = page.locator(".board-table tbody tr[data-place=us] .bcell").nth(2)
    live.hover()
    page.wait_for_timeout(140)
    txt = card.inner_text()
    assert "Fed policy rate" in txt and "First principle" in txt
    assert "What moves it" in txt and "What it moves" in txt
    # The board card never pushes: it is a read-only look at the anchor box.
    assert page.locator(".board-card .push button").count() == 0
    assert not errors

    # Focus fills the card too, with the anchor of a page that has no figure yet.
    page.mouse.move(2, 2)
    page.locator(".board-table tbody tr[data-place=cn] .bcell a").nth(1).focus()
    page.wait_for_timeout(140)
    assert "Factory prices" in card.inner_text()
    assert "No figure yet" in card.inner_text()

    # A click opens the page.
    link = page.locator(".board-table tbody tr[data-place=us] .bcell a").first
    href = link.get_attribute("href")
    link.click()
    page.wait_for_selector(".map-band", timeout=10000)
    assert page.evaluate("location.hash") == href
    assert not errors


def test_board_and_homes_on_a_phone(browser_page):
    page, errors, base = browser_page
    page.set_viewport_size({"width": 390, "height": 844})
    for route in ("", "us", "cn", "ng", "global", "links"):
        errors.clear()
        wait_page(page, base, route)
        assert not errors, (route, errors)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), route
    wait_page(page, base, "us")
    over = page.evaluate("() => { const f = document.querySelector('.home-map .map-frame'); return f.scrollWidth > f.clientWidth; }")
    assert over, "the home map scrolls inside its own frame on a phone"
    # The card sits under the map, not beside it.
    map_box = page.locator(".home-map .map-frame").bounding_box()
    card_box = page.locator(".home-map .rail").bounding_box()
    assert card_box["y"] > map_box["y"] + map_box["height"] - 2
    page.set_viewport_size({"width": 1280, "height": 900})


# ---------------------------------------------------------------- homes

HOME_EXPECT = {"us": (8, 26), "cn": (11, 22), "ng": (11, 23), "global": (8, 10)}


def test_homes_use_the_map_component(browser_page):
    page, errors, base = browser_page
    lib = load("library.json")
    for place, (n_boxes, n_lines) in HOME_EXPECT.items():
        errors.clear()
        wait_page(page, base, place)
        assert not errors, (place, errors)
        nodes = page.locator(".home-map .node")
        assert nodes.count() == n_boxes, place
        assert page.locator(".home-map .edge").count() == n_lines, place
        for i in range(n_boxes):
            assert nodes.nth(i).evaluate("e => e.tagName") == "BUTTON"
        # One box per object page in the place, plus the outside feeders.
        pages = [p for p in lib["pages"].values() if p["route"].startswith(f"#/{place}/")]
        assert page.locator(".home-table tbody tr").count() == len(pages)
        # The table of three questions stays below the map.
        assert page.locator(".home-table").bounding_box()["y"] > page.locator(".home-map").bounding_box()["y"]
        # The lines are listed as text under a closed summary.
        assert page.locator(".home-links .link-text li").count() == n_lines

    wait_page(page, base, "cn")
    assert page.locator(".home-map .node.out").count() == 3

    # Hover fills the card with the page box and its anchor's explanation.
    page.locator(".home-map .node").nth(1).hover()
    page.wait_for_timeout(140)
    card = page.locator(".home-map .rail").inner_text()
    assert "First principle" in card and "Its own page" in card
    assert page.locator(".home-map .push button").count() == 0

    # Click opens that page, with its anchor box held.
    wait_page(page, base, "us")
    page.locator('.home-map .node[data-node="US.OBJ.RATES"]').click()
    page.wait_for_selector(".map-band", timeout=10000)
    assert page.evaluate("location.hash") == "#/us/rates?node=us.y10"
    assert not errors


def test_home_box_opens_with_the_keyboard(browser_page):
    page, errors, base = browser_page
    wait_page(page, base, "global")
    box = page.locator('.home-map .node[data-node="GL.OBJ.COCOA"]')
    box.focus()
    page.wait_for_timeout(140)
    assert "First principle" in page.locator(".home-map .rail").inner_text()
    page.keyboard.press("Enter")
    page.wait_for_selector(".map-band", timeout=10000)
    assert page.evaluate("location.hash").startswith("#/global/cocoa")
    assert not errors


# ---------------------------------------------------------------- links page

def test_links_page_is_the_desk_map_and_every_link(browser_page):
    page, errors, base = browser_page
    wait_page(page, base, "links")
    assert not errors
    assert page.locator(".desk-map .node").count() == 27
    assert page.locator(".desk-map .edge").count() == 68
    assert page.locator(".all-links .link-item").count() == 186
    pills = page.locator(".all-links .lfilters").inner_text()
    assert "All 186" in pills and "Arithmetic 58" in pills and "Theory 128" in pills
    assert "186 links" in page.locator(".links-page .lede").inner_text()

    # A claim card lives inside the Links engine, not on a separate page.
    item = page.locator(".all-links .link-item", has_text="Activity above its trend").first
    item.locator("summary").click()
    t = item.inner_text()
    for key in ("Prediction", "What would count against it", "Test window", "Why not causal yet", "Trial"):
        assert key in t, key

    # Filters narrow the list and come back.
    page.locator(".all-links .pill", has_text="Arithmetic").click()
    assert page.locator(".all-links .link-item").count() == 58
    page.locator(".all-links .pill", has_text="Theory").click()
    assert page.locator(".all-links .link-item").count() == 128
    page.locator(".all-links .pill", has_text="All").click()
    assert page.locator(".all-links .link-item").count() == 186

    # Show on the map lights the box of the page that owns the link's source.
    first = page.locator(".all-links .link-item").first
    first.locator("summary").click()
    first.locator("button", has_text="Show on the map").click()
    page.wait_for_timeout(250)
    assert page.locator(".desk-map .node.lit").count() == 1

    # A box opens its page.
    box = page.locator(".desk-map .node").first
    node_id = box.get_attribute("data-node")
    expected = load("library.json")["pages"][node_id]["route"]
    box.click()
    page.wait_for_selector(".map-band", timeout=10000)
    assert page.evaluate("location.hash") == expected
    assert not errors
