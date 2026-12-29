<script>
  import { onMount } from "svelte";
  import CausalMap from "./CausalMap.svelte";
  import SideCard from "./SideCard.svelte";
  import { pushEffects, pushSummary } from "../../lib/map_logic.js";

  let {
    map, library, headline = "", asOf = "", holdNode = null, lit = null,
    onTileLight = null,
  } = $props();

  let litSet = $derived(lit && lit.length ? new Set(lit) : null);
  let nodesById = $derived(Object.fromEntries((library.nodes || []).map((n) => [n.id, n])));
  let linksById = $derived(Object.fromEntries((library.links || []).map((l) => [l.id, l])));
  let boxes = $derived((map.columns || []).flat());
  let anchor = $derived(map.anchor && boxes.includes(map.anchor)
    ? map.anchor : boxes[0] || null);

  let held = $state(null);
  let focused = $state(null);
  let lineFocus = $state(null);
  let trail = $state([]);
  let push = $state(0);
  let pushText = $state("");
  let badges = $state({});
  let pushActive = $state(false);
  let timers = [];
  let quietUntil = 0;

  function clearPush() {
    for (const t of timers) clearTimeout(t);
    timers = [];
    push = 0;
    pushText = "";
    badges = {};
    pushActive = false;
  }

  function hold(id) {
    if (!nodesById[id]) return;
    quietUntil = Date.now() + 450;
    clearPush();
    lineFocus = null;
    focused = null;
    held = id;
    const at = trail.indexOf(id);
    trail = at >= 0 ? trail.slice(0, at + 1) : [...trail, id].slice(-7);
    const frame = document.querySelector(".map-frame");
    if (frame) {
      const target = frame.querySelector(`[data-node="${id}"]`);
      if (target) frame.scrollTo({ left: Math.max(0, target.offsetLeft - frame.clientWidth / 2), behavior: "auto" });
    }
  }

  function hover(id, source = "mouse") {
    if (pushActive || (source === "mouse" && Date.now() < quietUntil)) return;
    lineFocus = null;
    focused = id;
  }
  function leave() {
    if (pushActive) return;
    focused = null;
    lineFocus = null;
  }
  function showLine(id) {
    clearPush();
    focused = null;
    lineFocus = id;
  }

  function suppose(dir) {
    clearPush();
    if (!held) return;
    push = dir;
    const result = pushEffects(map, linksById, held, dir);
    pushActive = true;
    pushText = pushSummary(result, nodesById);
    const still = typeof matchMedia !== "undefined" && matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (still) {
      badges = result.badges;
    } else {
      const byLevel = {};
      for (const [k, lv] of Object.entries(result.levels)) (byLevel[lv] ||= []).push(k);
      for (const [lv, keys] of Object.entries(byLevel)) {
        timers.push(setTimeout(() => {
          badges = { ...badges, ...Object.fromEntries(keys.map((k) => [k, result.badges[k]])) };
        }, Number(lv) * 420));
      }
    }
  }

  $effect(() => {
    if (anchor && !held) holdNode && nodesById[holdNode] ? hold(holdNode) : hold(anchor);
  });

  onMount(() => {
    const onShow = (ev) => {
      const id = ev.detail;
      if (!nodesById[id]) return;
      hold(id);
      const band = document.querySelector(".map-band");
      if (band) band.scrollIntoView({ behavior: "smooth", block: "center" });
    };
    window.addEventListener("lapis:show-node", onShow);
    return () => {
      window.removeEventListener("lapis:show-node", onShow);
      clearPush();
    };
  });
</script>

<section class="map-band" aria-label="Map of causes and effects">
  <div class="map-top">
    <b>Lapis</b><span>{map.map_title || map.title}</span>{#if asOf}<span class="date">Figures to {asOf}</span>{/if}
  </div>
  <p class="headline">{headline || `${map.map_title || map.title}. No figure yet. Touch a box to see what it is and what moves it.`}</p>
  <div class="stage">
    <div>
      {#if map.layout === "map"}
        <CausalMap {map} {nodesById} {linksById} {held} {focused} {lineFocus}
                   {badges} lit={litSet} {pushActive}
                   onHover={hover} onLeave={leave} onPick={hold} onLine={showLine} />
        <div class="key">
          <span><svg viewBox="0 0 38 8" aria-hidden="true"><path d="M0 4H38" stroke="#cfd4e8" stroke-width="2" /></svg>Arithmetic, always true</span>
          <span><svg viewBox="0 0 38 8" aria-hidden="true"><path d="M1 4H38" stroke="#cfd4e8" stroke-width="2.4" stroke-dasharray="2 5" stroke-linecap="round" /></svg>Theory, not yet tested on this desk</span>
          <span class="key-dark">Dark blue box: no figure stored yet</span>
        </div>
      {:else if map.layout === "pairs"}
        <div class="alt-layout" data-pairs>
          <h2>Pairs: one official count beside an independent one</h2>
          <ul>
            {#each library.pairs || [] as p (p[0])}
              <li><a href={"#/" + (nodesById[p[0]]?.home || "cn/cross-check")} onclick={() => hold(p[0])}>{p[1]}</a> beside {p[2]}</li>
            {/each}
          </ul>
        </div>
      {:else}
        <div class="alt-layout" data-timeline>
          <h2>Breaks: when a number changed meaning</h2>
          <ul>
            {#each library.breaks || [] as b (b[0])}
              <li>{b[1]}: {b[2]}. {b[3]}. {b[4]}</li>
            {/each}
          </ul>
        </div>
      {/if}
      <div class="trail" id="your-path">
        <span>Your path:</span>
        {#each trail as id, i (id + i)}
          {#if i}<span>to</span>{/if}
          <button type="button" data-go={id} onclick={() => {
            const at = trail.indexOf(id);
            trail = trail.slice(0, at + 1);
            hold(id);
          }}>{nodesById[id]?.label || id}</button>
        {/each}
      </div>
    </div>
    <SideCard {library} {nodesById} {linksById} {map} {held} {focused} {lineFocus} {push} {pushText}
              onHold={hold} onLine={showLine} onPush={suppose} onHover={hover} />
  </div>
  {#if map.loop}
    <p class="loop">The loop in words: {map.loop}</p>
  {/if}
  {#if map.kept_off && map.kept_off.length}
    <p class="kept">Kept off this map: {map.kept_off.join(" ")}</p>
  {/if}
</section>

<style>
  .map-band {
    background: #263b6b; color: #f4f5fb;
    padding: 18px max(16px, calc((100vw - 1360px) / 2 + 24px)) 24px;
    border-radius: 6px; margin-top: 12px;
  }
  .map-top { display: flex; flex-wrap: wrap; gap: 4px 20px; align-items: baseline; font-size: 15px; color: #cfd4e8; }
  .map-top b { font-size: 20px; color: #fff; font-weight: 700; }
  .map-top .date { margin-left: auto; }
  .headline {
    font-family: var(--sans); font-size: clamp(28px, 3.4vw, 44px); line-height: 1.08;
    font-weight: 600; letter-spacing: -0.015em; margin: 12px 0 22px; max-width: 30ch; color: #fff;
  }
  .stage { display: grid; grid-template-columns: minmax(0, 1fr) 348px; gap: 20px; align-items: start; }
  .key { display: flex; flex-wrap: wrap; gap: 4px 24px; margin-top: 10px; font-size: 14px; color: #cfd4e8; }
  .key svg { width: 38px; height: 8px; margin-right: 7px; vertical-align: middle; }
  .trail { display: flex; flex-wrap: wrap; gap: 4px 6px; font-size: 14px; min-height: 30px; margin-top: 12px; align-items: center; color: #cfd4e8; }
  .trail button { color: #fff; text-decoration: underline; text-underline-offset: 3px; padding: 5px 2px; min-height: 28px; }
  .loop, .kept { font-size: 14px; color: #dce0ee; margin: 14px 0 0; max-width: 90ch; }
  .alt-layout { background: #314b82; border-radius: 6px; padding: 18px 22px; min-height: 660px; }
  .alt-layout h2 { font-size: 22px; margin-bottom: 14px; }
  .alt-layout ul { padding: 0; list-style: none; display: grid; gap: 9px; font-size: 15px; }
  .alt-layout a { color: #fff; text-decoration: underline; }
  @media (max-width: 1080px) {
    .stage { grid-template-columns: minmax(0, 1fr); }
    .map-top .date { margin-left: 0; }
  }
</style>
