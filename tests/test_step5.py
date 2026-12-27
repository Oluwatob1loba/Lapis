"""Step 5 repairs: TEST-RULE-LEDGER, TEST-BACKUP, TEST-US-AUCTION-TYPE,
TEST-CALENDAR, TEST-BANNED-WORDS (08_BUILD_PLAN step 5)."""
from __future__ import annotations

import json
import re
import shutil
import sqlite3
import threading
from datetime import date, timedelta
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from desk import export, migrate, pipeline, store

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "site" / "public" / "data"
DIST = REPO / "site" / "dist"
FROZEN = {
    "US.T1.GROWTH_SLACK": "f11864dc583dbf595731d41389e4770e49e987e44f10940919d11f24b094f4bc",
    "US.T2.INFLATION": "89bc49908553825aec8c3cd2ec1547c8622d71a7600fdef94d6bd48a6be12332",
    "US.T3.POLICY_LIQUIDITY": "0990aacd388a12a241e39f9be720f606d90151e87c73cca9f6fe284e0adaa739",
    "US.T4.EXTERNAL": "bf85984877ae80cc498063ac031cf00ca104b1475ff4bb74ef639c4110538f9f",
    "US.T5.MARKET_PRICING": "04db2a69734967943574c9f0b9e5dad266698873572acb8b8ba17e7fe504dc31",
    "US.R1.RATES": "0424e71f5720ec7ea86f468802b088dbbb0e00f256053dbd259b4206adfe5683",
}


def test_rule_ledger():
    """Two builds with no change add no trial row; legacy copies are marked duplicate of."""
    from desk import rules
    by_id = {r["id"]: r for r in rules.RULES + rules.OBJECT_RULES}
    for rid, sha in FROZEN.items():
        assert rules.rule_hash(by_id[rid]) == sha, rid
    conn = sqlite3.connect(REPO / "data" / "desk.sqlite")
    conn.row_factory = sqlite3.Row
    assert conn.execute(
        "SELECT COUNT(*) FROM rule_trial WHERE supersedes LIKE 'duplicate of%'").fetchone()[0] > 0
    n = conn.execute("SELECT COUNT(*) FROM rule_trial").fetchone()[0]
    pipeline.record_trials(conn)
    pipeline.record_backfill_trial(conn)
    pipeline.record_trials(conn)
    pipeline.record_backfill_trial(conn)
    assert conn.execute("SELECT COUNT(*) FROM rule_trial").fetchone()[0] == n
    conn.close()

    fp = pipeline.input_fingerprint("X", "abc", "policy", "none")
    assert fp == pipeline.input_fingerprint("X", "abc", "policy", "none")
    assert fp != pipeline.input_fingerprint("X", "abc", "policy2", "none")


def test_backup(tmp_path):
    """30 simulated builds keep at most 11 copies, and the newest restores with integrity ok."""
    backups = tmp_path / "backups"
    backups.mkdir()
    live = tmp_path / "desk.sqlite"
    src = sqlite3.connect(REPO / "data" / "desk.sqlite")
    dst = sqlite3.connect(live)
    src.backup(dst)
    dst.close()
    src.close()
    base = date(2026, 12, 1)
    for i in range(30):
        p = backups / f"desk_pre_step2_{(base + timedelta(days=i)).strftime('%Y%m%d')}T120000Z.sqlite"
        p.write_bytes(live.read_bytes()[:2048])
    pr = store.prune_backups(backups)
    assert len(pr["kept"]) <= 11
    assert len(pr["removed"]) >= 19
    res = store.restore_backup(live, tmp_path / "restored.sqlite")
    assert res["integrity"] == "ok"
    assert res["observations"] > 0
    assert (tmp_path / "restored.sqlite").exists()
    assert migrate.BACKUP_DIR.exists()


def test_us_auction_type():
    """Three auction groups; no average mixes nominal, inflation-protected and floating issues."""
    rates = json.loads((DATA / "rates.json").read_text(encoding="utf-8"))
    groups = rates["auction_groups"]
    assert {g["group"] for g in groups} >= {"Nominal", "Inflation-protected", "Floating"}
    for g in groups:
        rows = [a for a in rates["auctions"] if (a.get("auction_group") or "Nominal") == g["group"]]
        assert rows and g["count"] >= len(rows)
        ys = [a["high_yield"] for a in rows if a["high_yield"] is not None]
        if ys and g["high_yield_mean"] is not None:
            assert abs(g["high_yield_mean"] - sum(ys) / len(ys)) < 0.001
    tips = [a for a in rates["auctions"] if a["is_inflation_protected"]]
    frns = [a for a in rates["auctions"] if a["is_floating"]]
    assert tips and all(a["auction_group"] == "Inflation-protected" for a in tips)
    assert frns and all(a["auction_group"] == "Floating" for a in frns)


def test_calendar():
    """Expected dates skip weekends and holidays, never lie in the past, and name passed dates."""
    holidays = export.load_holidays()
    assert "2026-12-25" in holidays
    d, note = export.expected_release("2026-12-25", "2026-12-24", 1, holidays)
    assert d == "2026-12-28" and note is None
    d, note = export.expected_release("2026-12-25", "2026-12-27", 1, holidays)
    assert d > "2026-12-27" and d == "2026-12-28"
    assert note == "Expected 25 December. Not seen yet."
    d, note = export.expected_release("2026-12-27", "2026-12-24", 1, holidays)
    assert d == "2026-12-28" and note is None
    rates = json.loads((DATA / "rates.json").read_text(encoding="utf-8"))
    for leg in rates["legs"]:
        exp = leg.get("next_release_expected")
        if exp:
            assert exp > rates["as_of"]
            assert date.fromisoformat(exp).weekday() < 5
            assert exp not in holidays
    closed = [l for l in rates["legs"] if l["series_id"] == "US.S6.TIC_OLD_BASIS"]
    assert len(closed) == 1
    assert closed[0]["closed_series"] is True and closed[0]["state"] == "closed series"
    assert closed[0]["stale"] is False and closed[0]["next_release_expected"] is None


def test_banned_words():
    """Board and rate page copy carry no raw keys, 0th pct, docs/12, hot or cool, or horizon buttons."""
    if not DIST.exists():
        pytest.skip("site/dist not built yet")
    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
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
            for route in ("#/", "#/rates"):
                page.goto(f"http://127.0.0.1:{httpd.server_port}/{route}", wait_until="networkidle")
                page.wait_for_selector(".board-table" if route == "#/" else ".eight-row h2")
                body = page.locator("body").inner_text()
                for bad in ("docs/12", "0th pct", "0.0th pct", "hot and", "cool of", "US.S4.", "US.S5.", "US.S6."):
                    assert bad not in body, (route, bad)
                assert re.search(r"\b\d+(?:\.\d+)?th pct\b", body, re.I) is None
                assert page.locator(".strip button", has_text=re.compile(r"^(3m|6m|12m)$")).count() == 0
            assert errors == []
            browser.close()
    finally:
        httpd.shutdown()
        thread.join(timeout=5)
