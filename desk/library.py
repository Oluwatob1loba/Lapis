"""Shared box and line library for all 27 maps (step 8b).

One register of boxes and links in config/library/, one map block per object config,
and one library.json on the site. Example values from the UI/UX return are never read.
"""
from __future__ import annotations

import json
import sqlite3
import tomllib
from datetime import date, timedelta

from .config import CONFIG, SITE_DATA, TODAY, load_series, utcnow

LIB_DIR = CONFIG / "library"
OBJECTS_DIR = CONFIG / "objects"


def load_library() -> dict:
    nodes = tomllib.loads((LIB_DIR / "nodes.toml").read_text(encoding="utf-8"))["node"]
    links = tomllib.loads((LIB_DIR / "links.toml").read_text(encoding="utf-8"))["link"]
    return {"nodes": {n["id"]: n for n in nodes}, "links": {l["id"]: l for l in links}}


def load_object_maps() -> dict:
    """Read the map block, engines and lights from every object config."""
    out = {}
    for path in sorted(OBJECTS_DIR.glob("*.toml")):
        cfg = tomllib.loads(path.read_text(encoding="utf-8"))
        m = cfg.get("map", {})
        out[cfg["id"]] = {
            "id": cfg["id"], "route": cfg["route"], "title": cfg["title"],
            "map_title": m.get("map_title") or cfg["title"],
            "layout": "map" if m.get("columns") else (
                "pairs" if cfg["id"] == "CN.OBJ.CROSSCHECK" else "timeline"),
            "columns": m.get("columns", []),
            "anchor": m.get("anchor") or None,
            "links": m.get("links", []),
            "not_drawn": m.get("not_drawn", []),
            "kept_off": m.get("kept_off", []),
            "loop": m.get("loop") or None,
            "engines": cfg.get("engines", []),
            "lights": m.get("lights", {}),
        }
    return out


def _fmt_value(v: float, units: str | None) -> str:
    u = (units or "").lower()
    if "percent" in u or "pp" in u or u in ("hours", "index"):
        return f"{v:.2f}%"
    if "usd million" in u:
        return f"{v / 1000:.1f}bn"
    if "usd" in u:
        return f"{v:,.1f}"
    return f"{v:,.2f}"


def _node_state(conn: sqlite3.Connection, sid: str, obs_date: str, basis: str, status: str,
                reg: dict, as_of: str) -> str:
    if status != "ok":
        return status
    cfg = reg.get(sid, {})
    lag = int(cfg.get("documented_lag_days") or 0)
    grace = int(cfg.get("grace_days") or 0)
    try:
        due = date.fromisoformat(obs_date) + timedelta(days=lag + grace)
        if due < date.fromisoformat(as_of) and basis != "observed":
            return "late"
    except ValueError:
        pass
    return "present"


def node_values(conn: sqlite3.Connection, lib: dict, as_of: str = TODAY) -> dict:
    """Latest stored value and state for every box that has a leg. Boxes without a leg stay dark."""
    reg = {s["id"]: s for s in load_series()}
    out = {}
    for nid, n in lib["nodes"].items():
        sid = n.get("leg")
        if not sid:
            out[nid] = {"value": None, "date": None, "state": "no figure yet",
                        "small": "No figure yet", "leg": None}
            continue
        row = conn.execute(
            """SELECT obs_date, value, value_status, published_at, published_basis
               FROM observation WHERE series_id=? AND published_at<=? AND value IS NOT NULL
               ORDER BY obs_date DESC LIMIT 1""", (sid, as_of)).fetchone()
        if not row:
            out[nid] = {"value": None, "date": None, "state": "no figure yet",
                        "small": "No figure yet", "leg": sid}
            continue
        obs_date, value, status, pub, basis = row
        units = reg.get(sid, {}).get("units")
        state = _node_state(conn, sid, obs_date, basis, status, reg, as_of)
        small = {
            "present": obs_date, "late": f"Late, {obs_date}",
            "provisional": f"Provisional, {obs_date}",
            "preliminary": f"Preliminary, {obs_date}",
            "missing": "Missing", "closed": f"Closed, {obs_date}",
        }.get(state, f"{state.capitalize()}, {obs_date}")
        out[nid] = {"value": _fmt_value(value, units), "date": obs_date, "state": state,
                    "small": small, "leg": sid}
    return out


def export_library(conn: sqlite3.Connection, out_dir=SITE_DATA, as_of: str = TODAY) -> dict:
    lib = load_library()
    maps = load_object_maps()
    values = node_values(conn, lib, as_of)
    nodes = []
    for nid, n in lib["nodes"].items():
        v = values[nid]
        nodes.append({
            "id": nid, "label": n["label"], "home": n["home"],
            "what": n["what"], "principle": n["principle"], "sure": n["sure"],
            "leg": n.get("leg"), "value": v["value"], "date": v["date"],
            "state": v["state"], "small": v["small"],
        })
    links = []
    for lid, l in lib["links"].items():
        item = {
            "id": lid, "from": l["from_node"], "to": l["to_node"],
            "sign": int(l["sign"]), "kind": l["kind"], "why": l["why"],
            "wrong_if": l["wrong_if"], "can_fool_you": l.get("can_fool_you", ""),
            "lag": l["lag"], "basis": l["basis"], "status": l["status"],
            "edge_id": l.get("edge_id"), "claim_ref": l.get("claim_ref"),
            "reading": l.get("reading", []),
        }
        links.append(item)
    # Pairs and breaks for the two pages without a map.
    pb = tomllib.loads((LIB_DIR / "pairs_breaks.toml").read_text(encoding="utf-8"))
    pairs, breaks = pb["pairs"], pb["breaks"]
    doc = {
        "generated_at": utcnow(), "version": 3, "as_of": as_of,
        "nodes": nodes, "links": links, "pages": maps,
        "pairs": pairs, "breaks": breaks,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "library.json").write_text(
        json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return doc
