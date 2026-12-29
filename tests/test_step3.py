"""Step 3 ship gate: TEST-RP-SHIP, TEST-ST-CHANCERATE (BUILD_CONTRACT section 5 step 3)."""
from __future__ import annotations

import json
import random
import re
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from desk import benchmarks

REPO = Path(__file__).resolve().parent.parent
DIST = REPO / "site" / "dist"
DATA = REPO / "site" / "public" / "data"

HEADINGS = [
    "1. What is it?",
    "2. Where does it stand?",
    "3. Which way is it going?",
    "4. What is it made of?",
    "5. What is moving it?",
    "6. How sure are we?",
    "7. What is priced in?",
    "8. What would change this read?",
]


def test_st_chancerate():
    """On a seeded random walk the hit rate falls inside the chance range; two runs agree."""
    rng = random.Random(7)
    x, rows = 100.0, []
    y, m = 2010, 1
    for _ in range(240):
        x += rng.gauss(0, 0.35)
        label = "High" if x > 101 else ("Low" if x < 99 else "Mid")
        rows.append({"as_of": f"{y:04d}-{m:02d}-28", "label": label, "ref": x})
        m += 1
        if m == 13:
            m, y = 1, y + 1
    a = benchmarks.summarize("US.R1.RATES", rows)
    b = benchmarks.summarize("US.R1.RATES", rows)
    assert a == b
    for key in ("chance_rate", "chance_p05", "chance_p95", "n_flips", "n_flat", "vintage_policy"):
        assert key in a
    assert a["chance_runs"] == 1000 and a["chance_seed"] == 20261227
    assert a["chance_p05"] <= a["hit_rate"]["rate"] <= a["chance_p95"]
    assert a["chance_p05"] <= a["chance_rate"] <= a["chance_p95"]
    assert a["n_flips"] == a["hit_rate"]["n"] and a["n_flat"] == a["hit_rate"]["flat"]
    assert a["chance_caption"] == "Describes how labels behaved. It is not a forecast score."

    # The exported report carries the chance rate beside every hit rate.
    exported = json.loads((DATA / "benchmarks.json").read_text(encoding="utf-8"))
    for rep in list(exported["rules"].values()) + [json.loads((DATA / "rates.json").read_text(encoding="utf-8"))["benchmark"]]:
        assert rep["chance_rate"] is not None
        assert rep["chance_p05"] <= rep["chance_rate"] <= rep["chance_p95"]
        assert "coin_flip" not in rep["hit_rate"]


def test_rp_ship():
    """Eight lines visible with no click, stale badge and reason, no 'number pct',
    every active flag as a sentence, and derived provenance URLs."""
    rates = json.loads((DATA / "rates.json").read_text(encoding="utf-8"))
    derived = [l for l in rates["legs"] if l["status"] == "derived"]
    assert len(derived) == 14
    for leg in derived:
        assert leg["source_url"], leg["leg"]
        assert leg["parents"], leg["leg"]
        assert all(p["source_url"] for p in leg["parents"]), leg["leg"]

    if not DIST.exists():
        pytest.skip("site/dist not built yet")
    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright

    stale_reason = "age 20 exceeds stale after 12"
    fixture = json.loads(json.dumps(rates))
    for leg in fixture["legs"]:
        if leg["series_id"] == "US.S6.UST_10Y":
            leg["stale"] = True
            leg["stale_reason"] = stale_reason
    obj = json.loads((DIST / "data" / "objects" / "US.OBJ.RATES.json").read_text(encoding="utf-8"))
    for d in obj["dimensions"]:
        if d["series_id"] == "US.S6.UST_10Y":
            d["stale"] = True
            d["stale_reason"] = stale_reason
    for leg in obj["legs"]:
        if leg["series_id"] == "US.S6.UST_10Y":
            leg["stale"] = True
            leg["stale_reason"] = stale_reason

    handler = partial(SimpleHTTPRequestHandler, directory=str(DIST))
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            errors = []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.route("**/data/rates.json", lambda route: route.fulfill(
                status=200, content_type="application/json", body=json.dumps(fixture)))
            page.route("**/data/objects/US.OBJ.RATES.json", lambda route: route.fulfill(
                status=200, content_type="application/json", body=json.dumps(obj)))
            page.goto(f"http://127.0.0.1:{httpd.server_port}/#/rates", wait_until="networkidle")
            page.wait_for_selector(".eight-row h2")

            heads = page.locator(".eight-row h2").all_inner_texts()
            assert heads == [h.split(". ", 1)[1] for h in HEADINGS]
            assert all(page.locator(".eight-row h2").nth(i).is_visible() for i in range(8))

            body = page.locator("body").inner_text()
            assert "The 10-year yield is" in body and "percentile of 10 years" in body
            assert re.search(r"\d+\s*pct\b", body, re.I) is None
            assert "Read on" in body and f"{len(rates['legs'])} of {len(rates['legs']) + len(rates['missing_legs'])} legs present" in body
            assert "coin flip 50%" not in body

            # Step 8c moved the vector table, the flags and the rule panel into the shared Rules engine.
            page.locator("#t-rules").click()
            page.locator("#e-rules table.data.vector").wait_for(timeout=10000)
            body = page.locator("body").inner_text()
            assert stale_reason in body
            assert page.locator(".state-badge.late").count() >= 1

            # Every active flag appears as its own sentence, and the chance caption is present.
            active = [x for x in rates["read"]["evidence"]["features"]["flags"] if x["active"]]
            assert active
            for flag in active:
                assert flag["text"] in body
                assert flag["id"] in body
            assert "Describes how labels behaved. It is not a forecast score." in body
            assert "Hikes (market pricing, not a forecast)" in body or "market pricing, not a forecast" in body

            # Global 3m/6m/12m horizon buttons are absent on this page.
            horizon = page.locator(".strip button", has_text=re.compile(r"^(3m|6m|12m)$"))
            assert horizon.count() == 0
            assert errors == []
            browser.close()
    finally:
        httpd.shutdown()
        thread.join(timeout=5)
