<script>
  // One home for all four places (01_UIUX_SPEC section 13):
  // the map component, one box per object page in this place plus the outside boxes that feed it,
  // then the table of three questions below.
  import { OBJECTS } from "../lib/routes.js";
  import { PLACE_INTRO, PLACE_LINK_NOTES, LINK_KIND_LABEL } from "../lib/place_links.js";
  import CausalMap from "./map/CausalMap.svelte";
  import SideCard from "./map/SideCard.svelte";

  let { place, board, index = [], library = null } = $props();

  let objects = $derived(index.filter((o) => o.place_id === place.id));
  let live = $derived(objects.filter((o) => o.state === "live").length);
  let notBuilt = $derived(objects.length - live);
  let status = $derived(board?.status || {});
  let liveRows = $derived(Object.fromEntries((board?.other_objects || []).map((o) => [o.id, o])));
  let intro = $derived(PLACE_INTRO[place.id] || "");
  let linkNote = $derived(PLACE_LINK_NOTES[place.id] || "");

  let allNodes = $derived(Object.fromEntries((library?.nodes || []).map((n) => [n.id, n])));
  let allLinks = $derived(library?.links || []);
  let pageByRoute = $derived(Object.fromEntries(Object.values(library?.pages || {}).map((p) => [p.route, p])));
  let prefix = $derived("#/" + place.id + "/");
  let order = $derived(OBJECTS.map((o) => o.id));
  let pages = $derived(
    Object.entries(library?.pages || {})
      .filter(([, p]) => (p.route || "").startsWith(prefix))
      .map(([id, p]) => ({ ...p, id: p.id || id }))
      .sort((a, b) => order.indexOf(a.id) - order.indexOf(b.id))
  );
  let pageIds = $derived(new Set(pages.map((p) => p.id)));

  // One box per object page. A page with no anchor box still gets a box, marked by its layout.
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
      date: a ? a.date : "",
      what: a ? `${a.label}: ${a.what}` : `${note}.`,
      principle: a ? a.principle : "",
      sure: a ? a.sure : "",
      home: p.route,
      href: a ? `${p.route}?node=${p.anchor}` : p.route,
      page: true,
    };
  }

  // Outside boxes: boxes from another place that feed a box on a page of this place.
  let feederIds = $derived.by(() => {
    const out = [];
    for (const l of allLinks) {
      const from = allNodes[l.from];
      const to = allNodes[l.to];
      if (!from || !to) continue;
      const toPage = pageByRoute[to.home];
      const fromPage = pageByRoute[from.home];
      if (toPage && pageIds.has(toPage.id) && !(fromPage && pageIds.has(fromPage.id)) && !out.includes(l.from)) {
        out.push(l.from);
      }
    }
    return out;
  });
  let feederNodes = $derived(feederIds.map((id) => ({ ...allNodes[id], href: `${allNodes[id].home}?node=${id}`, feeder: true })));
  let feederSet = $derived(new Set(feederIds));

  function boxIdFor(nodeId) {
    const n = allNodes[nodeId];
    if (!n) return null;
    const pg = pageByRoute[n.home];
    if (pg && pageIds.has(pg.id)) return pg.id;
    if (feederSet.has(nodeId)) return nodeId;
    return null;
  }

  let boxes = $derived([...feederNodes, ...pages.map(pageBox)]);
  let nodesById = $derived(Object.fromEntries(boxes.map((n) => [n.id, n])));
  let homeLinks = $derived.by(() => {
    const out = [];
    const seen = new Set();
    for (const l of allLinks) {
      const from = boxIdFor(l.from);
      const to = boxIdFor(l.to);
      if (!from || !to || from === to) continue;
      const key = `${from}>${to}|${l.sign}|${l.kind}`;
      if (seen.has(key)) continue;
      seen.add(key);
      out.push({ ...l, id: "h:" + l.id, from, to });
    }
    return out;
  });
  let linksById = $derived(Object.fromEntries(homeLinks.map((l) => [l.id, l])));
  let columns = $derived.by(() => {
    const cols = [];
    if (feederNodes.length) cols.push(feederNodes.map((n) => n.id));
    const pb = pages.map((p) => p.id);
    const n = pb.length;
    if (!n) return cols;
    const pc = n > 6 ? 3 : n > 2 ? 2 : 1;
    const base = Math.floor(n / pc);
    const rem = n % pc;
    let at = 0;
    for (let i = 0; i < pc; i++) {
      const size = base + (i < rem ? 1 : 0);
      if (size) cols.push(pb.slice(at, at + size));
      at += size;
    }
    return cols;
  });
  let homeMap = $derived({ layout: "map", columns, anchor: null, links: homeLinks.map((l) => l.id) });
  let safeLibrary = $derived(library || { pages: {}, nodes: [], links: [] });

  let focused = $state(null);
  let lineFocus = $state(null);
  function hover(id) { lineFocus = null; focused = id; }
  function leave() { focused = null; lineFocus = null; }
  function showLine(id) { focused = null; lineFocus = id; }
  function open(id) {
    const n = nodesById[id];
    if (n && n.href) location.hash = n.href;
  }

  function rowWhere(o) {
    if (o.state !== "live") return "Not built";
    const lr = liveRows[o.id];
    return lr ? lr.word : "Live";
  }
  function rowWay(o) {
    if (o.state !== "live") return "Not built";
    const lr = liveRows[o.id];
    return lr && lr.note ? lr.note : "See page";
  }
  function rowSure(o) {
    if (o.state !== "live") return "Not built";
    const lr = liveRows[o.id];
    return lr && lr.sure ? lr.sure : "See page";
  }
</script>

<div class="home-page">
  <p class="small">Place</p>
  <h1>{place.label}</h1>
  <p class="home-intro">{intro}</p>
  <p class="small home-count">
    {objects.length} objects: {live} live, {notBuilt} not built. {status.inputs_late ?? 0} inputs late.
  </p>

  <section class="home-map" aria-label="Map of {place.label} pages">
    <p class="map-cap">
      One box per page in {place.label}{#if feederNodes.length}, plus {feederNodes.length} outside {feederNodes.length === 1 ? "box that feeds it" : "boxes that feed it"}{/if}.
    </p>
    <div class="map-stage">
      <div>
        <CausalMap map={homeMap} {nodesById} {linksById} held={focused} {focused} {lineFocus}
                   outIds={feederSet} ariaLabel="Map of {place.label} pages" minWidth={760}
                   onHover={hover} onLeave={leave} onPick={open} onLine={showLine} />
        <div class="map-key">
          <span><i class="sw solid"></i>Arithmetic</span>
          <span><i class="sw dotted"></i>Theory</span>
          <span>Dark blue box: no figure stored yet</span>
        </div>
      </div>
      <SideCard library={safeLibrary} {nodesById} {linksById} map={homeMap}
                held={focused} {focused} {lineFocus} readOnly
                empty="Point at or focus a box to see the page it opens." />
    </div>
  </section>

  <table class="home-table" aria-label="{place.label} objects">
    <thead>
      <tr>
        <th scope="col">Object</th>
        <th scope="col">Where it stands</th>
        <th scope="col">Which way it is going</th>
        <th scope="col">How sure we are</th>
      </tr>
    </thead>
    <tbody>
      {#each objects as o (o.id)}
        <tr data-object={o.id}>
          <th scope="row"><a href={o.route}>{o.title}</a></th>
          <td>{rowWhere(o)}</td>
          <td>{rowWay(o)}</td>
          <td>{rowSure(o)}</td>
        </tr>
      {/each}
    </tbody>
  </table>

  <section class="home-links">
    <h2>Lines between the pages of {place.label}</h2>
    {#if homeLinks.length}
      <details class="link-details">
        <summary>Show {homeLinks.length} {homeLinks.length === 1 ? "line" : "lines"} as a list</summary>
        <ul class="link-text">
          {#each homeLinks as l (l.id)}
            <li>
              <a href={nodesById[l.from].href}>{nodesById[l.from].label}</a> &rarr; <a href={nodesById[l.to].href}>{nodesById[l.to].label}</a>
              <span class="small">({LINK_KIND_LABEL[l.kind] || l.kind})</span>
            </li>
          {/each}
        </ul>
      </details>
    {:else}
      <p class="small">No links between these pages.</p>
    {/if}
    {#if linkNote}<p class="small">{linkNote}</p>{/if}
  </section>
</div>

<style>
  .home-page { padding-bottom: 24px; }
  .home-page h1 { margin: 2px 0 6px; }
  .home-intro { margin: 0 0 6px; font-size: 16px; line-height: 1.5; max-width: 68ch; }
  .home-count { margin: 0 0 12px; color: var(--soft); }
  .home-map { background: var(--navy); color: #f1f6fa; border-radius: 6px; padding: 14px 16px 18px; margin: 0 0 20px; }
  .map-cap { margin: 0 0 10px; font-size: 15px; color: #d3e0ec; }
  .map-stage { display: grid; grid-template-columns: minmax(0, 1fr) 348px; gap: 20px; align-items: start; }
  .map-key { display: flex; flex-wrap: wrap; gap: 4px 24px; margin-top: 10px; font-size: 13px; color: #c4d5e6; }
  .sw { display: inline-block; width: 34px; height: 0; margin-right: 8px; vertical-align: middle; border-top: 2px solid #c4d5e6; }
  .sw.dotted { border-top-style: dotted; }
  .home-table { width: 100%; border-collapse: collapse; margin: 0 0 18px; }
  .home-table th, .home-table td { border-bottom: 1px solid var(--line); padding: 8px 10px 8px 0; text-align: left; vertical-align: top; font-size: 15px; }
  .home-table thead th { font-size: 13px; color: var(--soft); font-weight: 600; }
  .home-table tbody th { font-size: 15px; font-weight: 600; }
  .home-links h2 { margin: 0 0 8px; font-size: 25px; font-weight: 600; line-height: 1.2; }
  .link-details summary { cursor: pointer; font-size: 15px; color: var(--blue); min-height: 24px; }
  .link-text { list-style: none; margin: 10px 0 0; padding: 0; columns: 2; column-gap: 24px; }
  .link-text li { font-size: 13px; padding: 3px 0; break-inside: avoid; }
  .link-text .small { color: var(--soft); }
  .home-links > .small { margin-top: 8px; color: var(--soft); }

  @media (max-width: 1240px) {
    .map-stage { grid-template-columns: minmax(0, 1fr); }
  }
  @media (max-width: 700px) {
    .home-table thead { display: none; }
    .home-table, .home-table tbody, .home-table tr, .home-table th, .home-table td { display: block; width: 100%; }
    .home-table tr { border-bottom: 1px solid var(--line); padding: 6px 0; }
    .home-table tbody th { border: 0; padding: 2px 0; }
    .home-table td { border: 0; padding: 2px 0; }
    .home-table td:nth-child(2)::before { content: "Where: "; color: var(--soft); }
    .home-table td:nth-child(3)::before { content: "Which way: "; color: var(--soft); }
    .home-table td:nth-child(4)::before { content: "How sure: "; color: var(--soft); }
    .link-text { columns: 1; }
  }
</style>
