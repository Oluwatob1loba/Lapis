// Shared mechanics for all 27 maps (step 8b). No page-specific code here.

export function layoutPositions(columns, anchor) {
  const out = {};
  const n = Math.max(1, (columns || []).length);
  for (let c = 0; c < columns.length; c++) {
    const col = columns[c];
    const x = 9 + (c * 82) / Math.max(1, n - 1);
    const hasAnchor = col.includes(anchor);
    const rest = col.filter((id) => id !== anchor);
    // Keep the anchor near the vertical middle so it is visible on the first screen.
    const above = rest.slice(0, Math.ceil(rest.length / 2));
    const below = rest.slice(above.length);
    let ai = 0, bi = 0;
    for (let r = 0; r < col.length; r++) {
      const id = col[r];
      let y;
      if (hasAnchor) {
        if (id === anchor) y = 46;
        else if (above.includes(id)) y = above.length === 1 ? 20 : 10 + (ai++ * 28) / Math.max(1, above.length - 1);
        else y = below.length === 1 ? 76 : 64 + (bi++ * 26) / Math.max(1, below.length - 1);
      } else {
        y = 10 + (r * 80) / Math.max(1, col.length - 1);
      }
      out[id] = { x, y, col: c, row: r, main: id === anchor, out: c >= Math.ceil(n / 2) };
    }
  }
  return out;
}

export function edgePath(a, b, index) {
  const ax = a.x, ay = a.y, bx = b.x, by = b.y;
  if (Math.abs(ax - bx) < 1) {
    const up = by < ay;
    const s = up ? -1 : 1;
    return `M${ax} ${ay + s * 5.2}L${bx} ${by - s * 5.2}`;
  }
  const m = (bx - ax) / 2;
  const off = ((index % 3) - 1) * 0.9;
  return `M${ax + 7} ${ay + off}C${ax + 7 + m} ${ay + off} ${bx - 7 - m} ${by + off} ${bx - 7} ${by + off}`;
}

/**
 * Propagate a "suppose it rises / falls" direction through the map, one step at a time.
 * The new direction is the old direction times the line sign. If two routes disagree,
 * the box and everything after it reads "both ways".
 */
export function pushEffects(map, linksById, start, direction) {
  if (!start || !direction) return { badges: {}, reached: [], levels: {}, mixed: [], theorySteps: 0 };
  const edges = (map.links || []).map((id) => linksById[id]).filter(Boolean);
  const reach = new Set([start]);
  let changed = true;
  while (changed) {
    changed = false;
    for (const e of edges) {
      if (reach.has(e.from) && !reach.has(e.to)) { reach.add(e.to); changed = true; }
    }
  }
  const state = { [start]: direction };
  const level = { [start]: 0 };
  const done = new Set([start]);
  const order = [];
  let guard = 0;
  while (done.size < reach.size && guard++ < 40) {
    for (const k of reach) {
      if (done.has(k)) continue;
      const ins = edges.filter((e) => e.to === k && reach.has(e.from));
      if (!ins.every((e) => done.has(e.from))) continue;
      const values = new Set(ins.map((e) => state[e.from] * e.sign));
      state[k] = values.size > 1 || values.has(0) ? 0 : [...values][0];
      level[k] = 1 + Math.max(...ins.map((e) => level[e.from]));
      done.add(k);
      order.push(k);
    }
  }
  const badges = {};
  for (const k of reach) {
    badges[k] = state[k] > 0 ? "up" : state[k] < 0 ? "down" : "both ways";
  }
  const theorySteps = edges.filter((e) => reach.has(e.from) && e.kind !== "identity").length;
  return {
    badges, reached: order, levels: level,
    mixed: order.filter((k) => state[k] === 0),
    theorySteps,
  };
}

export function pushSummary(result, nodesById) {
  if (!result || !result.reached.length) return "Nothing further is drawn on this page.";
  const n = result.reached.length;
  const mix = result.mixed.length
    ? ` Watch ${result.mixed.map((k) => nodesById[k]?.label || k).join(", ")}: forces pull both ways, so the direction depends on which is bigger.`
    : "";
  return `The effect reaches ${n} other ${n === 1 ? "box" : "boxes"}.${mix} Dotted steps are theory. It is a suppose, not a forecast. It has no size and no date.`;
}

export function directionWord(sign) {
  return sign > 0 ? "up lifts it" : "up lowers it";
}

export function kindWord(kind) {
  return kind === "identity" ? "arithmetic" : "theory";
}

export function pagesWithNode(library, nodeId) {
  const out = [];
  for (const p of Object.values(library.pages || {})) {
    if ((p.columns || []).some((c) => c.includes(nodeId))) out.push(p);
  }
  return out;
}
