"""Step 8b contract: shared library, 27 maps, side card and push (LAPIS_UIUX_RETURN)."""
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
LIB = REPO / "config/library"
OBJ = REPO / "config/objects"


def load_lib():
    return json.loads((DATA / "library.json").read_text(encoding="utf-8"))


def test_library():
    doc = load_lib()
    nodes = {n["id"]: n for n in doc["nodes"]}
    links = {l["id"]: l for l in doc["links"]}
    assert len(nodes) == 123 and len(links) == 186 and len(doc["pages"]) == 27
    for n in nodes.values():
        for key in ("label", "home", "what", "principle", "sure"):
            assert n.get(key), (n["id"], key)
        assert n["home"].startswith("#/")
        assert len(n["what"].split()) <= 32, (n["id"], "what")
        assert len(n["principle"].split()) <= 38, (n["id"], "principle")
    for l in links.values():
        assert l["from"] in nodes and l["to"] in nodes, l["id"]
        assert l["sign"] in (1, -1), l["id"]
        assert l["kind"] in ("identity", "hypothesis"), l["id"]
        for key in ("why", "wrong_if", "basis"):
            assert l.get(key), (l["id"], key)
        if l["kind"] != "identity":
            assert l.get("can_fool_you"), (l["id"], "what can fool you")
    # Example values from the UI/UX archive are never copied into the build.
    for n in doc["nodes"]:
        assert "example" not in n, n["id"]
    # Existing graph register is matched, not duplicated.
    matched = [l for l in links.values() if l.get("edge_id")]
    assert len(matched) >= 15
    for l in matched:
        assert l["edge_id"] in {"E01", "E02", "E03", "E04", "E07", "E08", "E09", "E10", "E11", "E12"}
        if l.get("claim_ref"):
            assert (REPO / "config/graph/claims" / f"{l['claim_ref']}.yaml").exists()
    # L4 sign repair is present in the library and in the rates config.
    cfg = tomllib.loads((OBJ / "US.OBJ.RATES.toml").read_text(encoding="utf-8"))
    l4 = [x for x in cfg["links"] if x["id"] == "L4"][0]
    assert l4["sign"] == "-" and "federalreserve.gov" in l4["source"]
    assert links["us.fedhold>us.tp"]["sign"] == -1
    assert any("federalreserve.gov" in str(r[1]) for r in links["us.fedhold>us.tp"]["reading"])


def test_map_acyclic():
    doc = load_lib()
    links = {l["id"]: l for l in doc["links"]}
    for pid, p in doc["pages"].items():
        es = [links[lid] for lid in p["links"]]
        adj = {}
        for e in es:
            adj.setdefault(e["from"], []).append(e["to"])
        state, cycles = {}, []
        def dfs(u):
            state[u] = 1
            for v in adj.get(u, []):
                if state.get(v) == 1:
                    cycles.append((u, v))
                elif not state.get(v):
                    dfs(v)
            state[u] = 2
        for u in list(adj):
            if not state.get(u):
                dfs(u)
        assert not cycles, (pid, cycles)
        if p["layout"] == "map":
            assert p["loop"], pid
        # A cut link is listed in not_drawn and its page names the loop in words.
        for cut in p["not_drawn"]:
            assert cut not in p["links"], (pid, cut)
            assert p["loop"], (pid, cut)


def test_map_complete():
    doc = load_lib()
    nodes = {n["id"]: n for n in doc["nodes"]}
    links = {l["id"]: l for l in doc["links"]}
    used = set()
    for pid, p in doc["pages"].items():
        boxes = [b for col in p["columns"] for b in col]
        if p["layout"] == "map":
            assert 7 <= len(boxes) <= 19, (pid, len(boxes))
            assert len(p["columns"]) <= 6 and all(len(c) <= 6 for c in p["columns"])
            used.update(boxes)
            for b in boxes:
                assert b in nodes, (pid, b)
                assert any(links[lid]["from"] == b or links[lid]["to"] == b for lid in p["links"]), (pid, b)
            for lid in p["links"]:
                assert lid in links, (pid, lid)
                e = links[lid]
                assert e["from"] in boxes and e["to"] in boxes, (pid, lid)
            assert len(doc["pages"][pid]["lights"]) == 8
            for q, ids in doc["pages"][pid]["lights"].items():
                assert all(i in boxes for i in ids), (pid, q)
    assert used == set(nodes), sorted(set(nodes) - used)
    # Every object config owns its map block, engines and eight tile lights.
    for path in OBJ.glob("*.toml"):
        cfg = tomllib.loads(path.read_text(encoding="utf-8"))
        assert cfg["map"] and cfg["engines"] and len(cfg["map"]["lights"]) == 8, path.name


def test_link_standing():
    doc = load_lib()
    for l in doc["links"]:
        assert l["kind"] != "association", l["id"]
        text = " ".join(str(l.get(k, "")) for k in ("why", "wrong_if", "can_fool_you", "basis"))
        assert "supported" not in text.lower(), l["id"]
        assert "trial" not in text.lower(), l["id"]


def test_oil():
    doc = load_lib()
    links = {l["id"]: l for l in doc["links"]}
    inflation = {"us.infl", "us.services", "us.goods", "us.shelter", "cn.cpi", "ng.headline", "ng.core"}
    for l in links.values():
        if l["from"] == "gl.oil":
            assert l["to"] not in inflation, l["id"]


def test_coins():
    doc = load_lib()
    for n in doc["nodes"]:
        assert "dollar coin" not in n["label"].lower(), n["id"]
    for l in doc["links"]:
        from_label = next(n["label"] for n in doc["nodes"] if n["id"] == l["from"])
        assert "dollar coin" not in from_label.lower(), l["id"]


def test_shared_box():
    doc = load_lib()
    for n in doc["nodes"]:
        carriers = [p for p in doc["pages"].values()
                    if any(n["id"] in col for col in p["columns"])]
        assert carriers, n["id"]
        assert all(c["route"] == n["home"] for c in carriers if c["route"] == n["home"])
        if n["value"] is not None:
            assert n["date"] and n["state"] in ("present", "late", "provisional", "preliminary", "closed"), n["id"]
        else:
            assert n["state"] == "no figure yet", n["id"]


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
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        yield page, errors, server
        browser.close()


def wait(page, base, route):
    page.goto(f"{base}#/{route}", wait_until="networkidle")
    page.wait_for_selector(".map-band", timeout=15000)
    page.wait_for_timeout(120)


def badge_of(page, node_id):
    el = page.locator(f'.map-frame [data-node="{node_id}"] .badge')
    return el.inner_text().strip() if el.count() else ""


def test_push(browser_page):
    page, errors, base = browser_page
    # Rates: Fed policy rate rises.
    wait(page, base, "us/rates")
    assert not errors, errors
    page.locator('[data-node="us.policy"]').click()
    page.locator('[data-push="1"]').click()
    page.wait_for_timeout(2000)
    for nid in ("us.policy", "us.y2", "us.path", "us.y10"):
        assert badge_of(page, nid) == "↑ up", (nid, badge_of(page, nid))
    assert badge_of(page, "us.curve") == "both ways"
    assert badge_of(page, "us.rec") == "both ways"
    say = page.locator("[data-push-say]").inner_text()
    assert "reaches 9 other boxes" in say and "Dotted steps are theory" in say
    assert "not a forecast" in say

    # Oil: world oil supply falls.
    wait(page, base, "global/oil")
    page.locator('[data-node="gl.supply"]').click()
    page.locator('[data-push="-1"]').click()
    page.wait_for_timeout(2000)
    assert badge_of(page, "gl.stocks") == "↓ down"
    assert badge_of(page, "gl.oil") == "↑ up"
    assert badge_of(page, "ng.fuel") == "↑ up"
    assert "reaches 7 other boxes" in page.locator("[data-push-say]").inner_text()

    # Naira page: oil price rises, pump prices pulled both ways.
    wait(page, base, "ng/external")
    page.locator('[data-node="gl.oil"]').click()
    page.locator('[data-push="1"]').click()
    page.wait_for_timeout(2000)
    assert badge_of(page, "ng.naira") == "↓ down"
    assert badge_of(page, "ng.fuel") == "both ways"
    assert "pull both ways" in page.locator("[data-push-say]").inner_text()


def test_same_as_touch(browser_page):
    page, errors, base = browser_page
    wait(page, base, "us/rates")
    assert not errors, errors
    # Keyboard focus on a box fills the same card as a click.
    page.locator('[data-node="us.tp"]').focus()
    page.wait_for_timeout(80)
    assert "Term premium" in page.locator(".rail h3").inner_text()
    page.locator('[data-node="us.tp"]').press("Enter")
    page.wait_for_timeout(80)
    assert "Suppose it rises" in page.locator(".rail").inner_text()
    assert page.locator('[data-node="us.tp"]').get_attribute("aria-pressed") == "true"
    # A line row is reachable as a button on the drawing and in the card.
    assert page.locator(".map-frame .hit[data-line]").count() >= 1
    page.locator(".rail .rail-chip").first.click()
    page.wait_for_timeout(80)
    assert page.locator(".rail .push").count() == 1


def test_phone_map(browser_page):
    page, errors, base = browser_page
    page.set_viewport_size({"width": 390, "height": 844})
    wait(page, base, "us/rates")
    assert not errors, errors
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    assert page.locator(".map-frame").evaluate("e => e.scrollWidth >= e.clientWidth")
    page.locator('[data-node="us.y10"]').click()
    page.wait_for_timeout(80)
    box = page.locator('[data-node="us.y10"]').bounding_box()
    frame = page.locator(".map-frame").bounding_box()
    assert box and frame and frame["x"] <= box["x"] <= frame["x"] + frame["width"] + 1
    rail = page.locator(".rail").bounding_box()
    assert rail and rail["y"] >= frame["y"] + frame["height"] - 2
    page.set_viewport_size({"width": 1280, "height": 800})


def test_colour_role(browser_page):
    page, errors, base = browser_page
    wait(page, base, "us/rates")
    assert not errors, errors
    lime = "rgb(205, 227, 42)"
    # Held box, current push button and lit wires only.
    assert page.locator('[data-node="us.y10"].sel').evaluate("e => getComputedStyle(e).backgroundColor") == lime
    page.locator('[data-node="us.policy"]').click()
    page.locator('[data-push="1"]').click()
    assert page.locator('[data-push="1"]').evaluate("e => getComputedStyle(e).backgroundColor") == lime
    # No state word or figure is coloured by direction.
    vals = page.locator('.node .value, .node .small, .badge').evaluate_all(
        "els => els.map(e => getComputedStyle(e).color)")
    assert set(vals) <= {"rgb(12, 33, 64)", "rgb(255, 255, 255)", "rgb(207, 222, 237)", "rgb(64, 84, 109)"}


def test_no_fetch(browser_page):
    page, errors, base = browser_page
    external = []
    page.on("request", lambda r: external.append(r.url) if not r.url.startswith(base.rsplit("/index.html", 1)[0]) and not r.url.startswith("data:") else None)
    wait(page, base, "us/inflation")
    assert not errors, errors
    assert not external, external


def test_object_page(browser_page):
    page, errors, base = browser_page
    for route in ("us/inflation", "ng/external", "cn/cross-check", "ng/breaks"):
        wait(page, base, route)
        assert not errors, errors
        assert page.locator("main h1").count() == 1, route
        band = page.locator(".map-band").bounding_box()
        foot = page.locator(".site-foot").bounding_box()
        assert band and foot and band["y"] < foot["y"], route
        assert page.locator(".trail#your-path").count() == 1, route
    # Live page: map comes before the eight questions, which still come before the footer.
    wait(page, base, "us/inflation")
    band = page.locator(".map-band").bounding_box()
    lines = page.locator(".eight-lines").bounding_box()
    foot = page.locator(".site-foot").bounding_box()
    assert band["y"] < lines["y"] < foot["y"]
