<script>
  // Step 8d, #/links (01_UIUX_SPEC section 13):
  // the whole-desk map (pages as boxes, lines where a link crosses from one page's home to another),
  // then the Links engine with every link on the desk.
  import { onMount } from "svelte";
  import { PLACES } from "../lib/routes.js";
  import CausalMap from "./map/CausalMap.svelte";
  import LinksEngine from "./engines/LinksEngine.svelte";

  let { library, graph = null } = $props();

  let allNodes = $derived(Object.fromEntries((library?.nodes || []).map((n) => [n.id, n])));
  let allLinks = $derived(library?.links || []);
  let pageByRoute = $derived(Object.fromEntries(Object.values(library?.pages || {}).map((p) => [p.route, p])));
  let pageList = $derived(Object.values(library?.pages || {}));

  let pagesByPlace = $derived.by(() => {
    const out = {};
    for (const pl of PLACES) out[pl.id] = [];
    for (const p of pageList) {
      const pl = PLACES.find((x) => (p.route || "").startsWith("#/" + x.id + "/"));
      if (pl) out[pl.id].push(p);
    }
    return out;
  });

  function pageBox(p) {
    const a = p.anchor ? allNodes[p.anchor] : null;
    const word = p.layout === "pairs" ? "Pairs" : p.layout === "timeline" ? "Timeline" : "No figure yet";
    const note = p.layout === "pairs" ? "Two counts side by side"
      : p.layout === "timeline" ? "When numbers changed meaning" : "No figure stored";
    return {
      id: p.id,
      label: p.map_title || p.title,
      value: a ? (a.value || null) : word,
      small: a ? a.small : note,
      state: a ? a.state : "present",
      href: p.route,
      home: p.route,
    };
  }

  let boxes = $derived(pageList.map(pageBox));
  let nodesById = $derived(Object.fromEntries(boxes.map((n) => [n.id, n])));
  let columns = $derived(PLACES.map((pl) => (pagesByPlace[pl.id] || []).map((p) => p.id)).filter((c) => c.length));

  // One line per pair of pages. A pair is solid only when every link in it is arithmetic.
  let pairLinks = $derived.by(() => {
    const byPair = new Map();
    for (const l of allLinks) {
      const fp = pageByRoute[allNodes[l.from]?.home];
      const tp = pageByRoute[allNodes[l.to]?.home];
      if (!fp || !tp || fp.id === tp.id) continue;
      const key = fp.id + ">" + tp.id;
      const cur = byPair.get(key) || { id: "p:" + key, from: fp.id, to: tp.id, count: 0, arithmetic: 0, theory: 0, kind: "identity" };
      cur.count += 1;
      if (l.kind === "identity") cur.arithmetic += 1; else cur.theory += 1;
      cur.kind = cur.theory === 0 ? "identity" : "hypothesis";
      byPair.set(key, cur);
    }
    return [...byPair.values()];
  });
  let linksById = $derived(Object.fromEntries(pairLinks.map((l) => [l.id, l])));
  let deskMap = $derived({ layout: "map", columns, anchor: null, links: pairLinks.map((l) => l.id) });
  let crossCount = $derived(pairLinks.reduce((s, l) => s + l.count, 0));

  let focused = $state(null);
  let litPage = $state(null);
  function hover(id) { focused = id; }
  function leave() { focused = null; }
  function open(id) {
    const n = nodesById[id];
    if (n && n.href) location.hash = n.href;
  }

  let claims = $derived.by(() => {
    const out = {};
    for (const e of graph?.edges || []) if (e.edge_id && e.claim) out[e.edge_id] = { claim: e.claim, trial: e.trial || null };
    return out;
  });
  let allLinksObj = $derived({ map: { links: allLinks.map((l) => l.id) } });

  onMount(() => {
    const onShow = (ev) => {
      const n = allNodes[ev.detail];
      const pg = n ? pageByRoute[n.home] : null;
      if (!pg) return;
      litPage = pg.id;
      document.querySelector(".desk-map")?.scrollIntoView({ behavior: "smooth", block: "start" });
    };
    window.addEventListener("lapis:show-node", onShow);
    return () => window.removeEventListener("lapis:show-node", onShow);
  });
</script>

<div class="ref-page links-page">
  <p class="small">Reference</p>
  <h1>Links across the desk</h1>
  <p class="lede">
    Every page as one box. A line joins two pages when a link goes from a box whose home is one page to a box whose home is another.
    {pageList.length} pages, {allLinks.length} links, {pairLinks.length} lines between pairs of pages.
  </p>

  <section class="desk-map" aria-label="Whole-desk map">
    <div class="desk-band">
      <p class="desk-cap">
        Columns: {PLACES.map((p) => p.short).join(", ")}. One line per pair of pages; {crossCount} links cross between pages.
      </p>
      <CausalMap map={deskMap} {nodesById} {linksById} held={null} {focused} lineFocus={null}
                 lit={litPage ? new Set([litPage]) : null}
                 ariaLabel="Whole-desk map: pages as boxes" minWidth={1120} height={1040}
                 onHover={hover} onLeave={leave} onPick={open} />
      <div class="desk-key">
        <span><i class="sw solid"></i>Arithmetic</span>
        <span><i class="sw dotted"></i>Theory</span>
        <span>Dark blue box: no figure stored yet</span>
      </div>
    </div>
  </section>

  <section class="all-links">
    <h2>Every link</h2>
    <p class="small">Open a link for why it should hold, what would prove it wrong, and its source. Claim cards appear where one exists.</p>
    <LinksEngine library={library} obj={allLinksObj} {claims} />
  </section>
</div>

<style>
  .links-page { padding-bottom: 32px; }
  .lede { max-width: 68ch; }
  .desk-map { margin: 16px 0 26px; }
  .desk-band { background: var(--navy); color: #f4f5fb; border-radius: 6px; padding: 14px 16px 18px; }
  .desk-cap { margin: 0 0 10px; font-size: 14px; color: #dce0ee; }
  .desk-key { display: flex; flex-wrap: wrap; gap: 4px 24px; margin-top: 10px; font-size: 13px; color: #cfd4e8; }
  .sw { display: inline-block; width: 34px; height: 0; margin-right: 8px; vertical-align: middle; border-top: 2px solid #cfd4e8; }
  .sw.dotted { border-top-style: dotted; }
  .all-links h2 { font-size: 28px; font-weight: 600; line-height: 1.2; margin: 0 0 6px; }
  .all-links > .small { margin: 0 0 12px; color: var(--soft); }
</style>
