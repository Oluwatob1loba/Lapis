<script>
  import { layoutPositions, edgePath } from "../../lib/map_logic.js";

  let {
    map, nodesById, linksById, held, focused = null, lineFocus = null,
    badges = {}, lit = null, pushActive = false,
    onHover, onLeave, onPick, onLine,
    outIds = null, ariaLabel = "Map of what moves this page", minWidth = null, height = 660,
  } = $props();

  let pos = $derived(layoutPositions(map.columns, map.anchor));
  let boxes = $derived(
    (map.columns || []).flatMap((col, c) => col.map((id, r) => ({ id, c, r })))
      .sort((a, b) => a.c - b.c || a.r - b.r)
  );
  let edgeList = $derived(
    (map.links || []).map((id, i) => {
      const link = linksById[id];
      return link ? { id, i, link, d: edgePath(pos[link.from], pos[link.to], i) } : null;
    }).filter(Boolean)
  );
  let boxRows = $derived(
    boxes.map((b) => ({ ...b, n: nodesById[b.id], p: pos[b.id] })).filter((b) => b.n && b.p)
  );

  let near = $derived.by(() => {
    const key = focused || held;
    if (pushActive) return new Set(Object.keys(badges));
    if (lit) return new Set(lit);
    if (!key) return new Set();
    const set = new Set([key]);
    for (const e of edgeList) if (e.link.from === key || e.link.to === key) { set.add(e.link.from); set.add(e.link.to); }
    return set;
  });
  let nearEdges = $derived.by(() => {
    const key = focused || held;
    if (pushActive) return new Set(edgeList.filter((e) => near.has(e.link.from)).map((e) => e.id));
    if (lit) return new Set(edgeList.filter((e) => lit.has(e.link.from) && lit.has(e.link.to)).map((e) => e.id));
    if (!key) return new Set();
    return new Set(edgeList.filter((e) => e.link.from === key || e.link.to === key).map((e) => e.id));
  });
</script>

<div class="map-frame" role="group" aria-label={ariaLabel}>
  <div class="map-body" style="min-width:{minWidth || Math.max(880, (map.columns || []).length * 170)}px; height:{height}px">
    <svg class="wires" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
      {#each edgeList as e (e.id)}
        <path class={["edge", e.link.kind === "identity" ? "identity" : "theory", nearEdges.has(e.id) && "on", near.size > 0 && !nearEdges.has(e.id) && "off"]}
              d={e.d} />
        <path class="hit" d={e.d} data-line={e.id}
              role="button" tabindex="-1" aria-label="Line from {nodesById[e.link.from]?.label} to {nodesById[e.link.to]?.label}"
              onclick={() => onLine?.(e.id)}
              onkeydown={(ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onLine?.(e.id); } }} />
      {/each}
    </svg>
    {#each boxRows as b (b.id)}
      <button type="button"
              class={["node", b.p.main && "main", (outIds ? outIds.has(b.id) : b.p.out) && "out", !b.n.value && "dark", held === b.id && "sel",
                      near.has(b.id) && held !== b.id && "rel", near.size > 0 && !near.has(b.id) && "off", lit && lit.has(b.id) && "lit"]}
              style="left:{b.p.x}%;top:{b.p.y}%"
              data-node={b.id}
              aria-pressed={held === b.id}
              onmouseenter={() => onHover?.(b.id, "mouse")}
              onfocus={() => onHover?.(b.id, "focus")}
              onmouseleave={() => onLeave?.()}
              onclick={() => onPick?.(b.id)}>
        <span class="label">{b.n.label}</span>
        <strong class={["value", !b.n.value && "no-value"]}>{b.n.value || "No figure yet"}</strong>
        <small class="small">{b.n.state === "present" ? b.n.small : b.n.state === "no figure yet" ? "No figure yet" : b.n.small}</small>
        {#if badges[b.id]}
          <i class={["badge", badges[b.id] === "both ways" && "mixed"]}>{badges[b.id] === "up" ? "↑ up" : badges[b.id] === "down" ? "↓ down" : "both ways"}</i>
        {/if}
      </button>
    {/each}
  </div>
</div>

<style>
  .map-frame { overflow-x: auto; border-radius: 6px; background: var(--map-ground, #1c4376); }
  .map-body { position: relative; }
  .wires { position: absolute; inset: 0; width: 100%; height: 100%; }
  .edge { fill: none; stroke: #7f9dbe; stroke-width: 0.34; opacity: 0.6; transition: opacity 0.15s; }
  .edge.theory { stroke-dasharray: 0.5 1.2; stroke-linecap: round; }
  .edge.on { stroke: #cde32a; opacity: 1; stroke-width: 0.6; }
  .edge.off { opacity: 0.14; }
  .hit { fill: none; stroke: transparent; stroke-width: 2.4; pointer-events: stroke; cursor: pointer; }
  .node {
    position: absolute; transform: translate(-50%, -50%); width: 15.4%; min-height: 62px;
    padding: 7px 9px; background: #f4f9fb; color: #0c2140; border-radius: 4px;
    line-height: 1.2; font-size: 13px; text-align: left; transition: opacity 0.15s;
  }
  .node .label { display: block; font-weight: 500; }
  .node .value { display: block; font-size: 19px; font-weight: 600; letter-spacing: -0.01em; margin-top: 2px; font-variant-numeric: tabular-nums; }
  .node .small { display: block; font-size: 13px; color: #40546d; }
  .node.main { padding: 13px 9px; }
  .node.main .value { font-size: 32px; }
  .node.main .value.no-value { font-size: 18px; }
  .node.out { background: #25508a; color: #fff; }
  .node.out .small { color: #cfdeed; }
  .node.dark { background: #25508a; color: #fff; }
  .node.dark .small { color: #cfdeed; }
  .node.rel { box-shadow: 0 0 0 2px #cde32a; }
  .node.lit { box-shadow: 0 0 0 2px #cde32a; }
  .node.off { opacity: 0.32; }
  .node.sel { background: #cde32a; color: #0c2140; box-shadow: none; }
  .node.sel .small { color: #0c2140; }
  .node:focus-visible { outline: 3px solid #cde32a; outline-offset: 2px; }
  .badge {
    position: absolute; right: -8px; top: -11px; font-style: normal; font-weight: 700;
    background: #cde32a; color: #0c2140; border: 2px solid #1c4376; border-radius: 14px;
    padding: 1px 8px; font-size: 13px; white-space: nowrap;
  }
  .badge.mixed { background: #f4f9fb; }
  @media (prefers-reduced-motion: reduce) { .node, .edge { transition: none; } }
</style>
