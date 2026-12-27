<script>
  // One home for all four places: a row per object, then a small drawing of the links inside the place.
  import { OBJECTS } from "../lib/routes.js";
  import { PLACE_INTRO, PLACE_LINKS, PLACE_LINK_NOTES, LINK_KIND_LABEL } from "../lib/place_links.js";

  let { place, board, index = [] } = $props();

  let objects = $derived(index.filter((o) => o.place_id === place.id));
  let live = $derived(objects.filter((o) => o.state === "live").length);
  let notBuilt = $derived(objects.length - live);
  let status = $derived(board?.status || {});
  let liveRows = $derived(Object.fromEntries((board?.other_objects || []).map((o) => [o.id, o])));
  let intro = $derived(PLACE_INTRO[place.id] || "");
  let links = $derived(PLACE_LINKS[place.id] || []);
  let linkNote = $derived(PLACE_LINK_NOTES[place.id] || "");

  function shortLabel(o) {
    if (o.place_id === "us") return o.title.replace(/^US /, "");
    if (o.place_id === "cn") return o.title.replace(/^China /, "");
    if (o.place_id === "ng") return o.title.replace(/^Nigeria /, "");
    return o.title;
  }

  let nodes = $derived(
    objects.map((o, i) => {
      const n = objects.length;
      const ang = -Math.PI / 2 + (2 * Math.PI * i) / Math.max(n, 1);
      return {
        id: o.id, title: o.title, route: o.route, state: o.state,
        label: shortLabel(o),
        x: Math.round(320 + 248 * Math.cos(ang)),
        y: Math.round(140 + 92 * Math.sin(ang)),
      };
    })
  );
  let nodeById = $derived(Object.fromEntries(nodes.map((n) => [n.id, n])));
  let drawn = $derived(
    links
      .map(([a, b, kind]) => {
        const na = nodeById[a];
        const nb = nodeById[b];
        return na && nb ? { a: na, b: nb, kind } : null;
      })
      .filter(Boolean)
  );
  let linkText = $derived(
    links.map(([a, b, kind]) => {
      const na = nodeById[a];
      const nb = nodeById[b];
      if (!na || !nb) return null;
      return { a: na, b: nb, kind: LINK_KIND_LABEL[kind] || kind };
    }).filter(Boolean)
  );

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
    <h2>Links inside {place.label}</h2>
    {#if drawn.length}
      <svg class="link-drawing" viewBox="0 0 640 290" role="img" aria-label="Links between the objects of {place.label}">
        {#each drawn as e (e.a.id + e.b.id)}
          <line x1={e.a.x} y1={e.a.y} x2={e.b.x} y2={e.b.y} class="edge {e.kind}" />
        {/each}
        {#each nodes as n (n.id)}
          <a href={n.route}>
            <circle cx={n.x} cy={n.y} r="5" class={n.state === "live" ? "node live" : "node"} />
            <text x={n.x} y={n.y + (n.y > 140 ? 20 : -12)} text-anchor="middle" class="node-label">{n.label}</text>
          </a>
        {/each}
      </svg>
      <ul class="link-text">
        {#each linkText as l (l.a.id + l.b.id)}
          <li>
            <a href={l.a.route}>{l.a.title}</a> &harr; <a href={l.b.route}>{l.b.title}</a>
            <span class="small">({l.kind})</span>
          </li>
        {/each}
      </ul>
    {:else}
      <p class="small">No links between these objects inside this place.</p>
    {/if}
    {#if linkNote}<p class="small">{linkNote}</p>{/if}
  </section>
</div>

<style>
  .home-page { padding-bottom: 24px; }
  .home-page h1 { margin: 2px 0 6px; }
  .home-intro { margin: 0 0 6px; font-size: 15px; max-width: 72ch; }
  .home-count { margin: 0 0 10px; }
  .home-table { width: 100%; border-collapse: collapse; margin: 0 0 14px; }
  .home-table th, .home-table td { border-bottom: 1px solid var(--line); padding: 7px 10px 7px 0; text-align: left; vertical-align: top; font-size: 13px; }
  .home-table thead th { font-size: 12px; color: var(--ink2); font-weight: 600; }
  .home-table tbody th { font-size: 15px; font-weight: 600; }
  .home-links h2 { margin: 14px 0 6px; font-size: 17px; font-weight: 600; }
  .link-drawing { width: 100%; max-width: 640px; height: auto; display: block; margin: 0 0 8px; }
  .edge { stroke: var(--ink2); stroke-width: 1.2; }
  .edge.association { stroke-dasharray: 4 3; }
  .edge.parent { stroke: var(--line); stroke-dasharray: 2 3; }
  .edge.identity { stroke: var(--ink); stroke-width: 1.6; }
  .edge.cross-check { stroke-dasharray: 1 3; }
  .node { fill: var(--ink2); }
  .node.live { fill: var(--accent); }
  .node-label { font-size: 12px; fill: var(--ink); }
  .link-text { list-style: none; margin: 0; padding: 0; columns: 2; column-gap: 24px; }
  .link-text li { font-size: 13px; padding: 2px 0; break-inside: avoid; }
  @media (max-width: 700px) {
    .home-table thead { display: none; }
    .home-table, .home-table tbody, .home-table tr, .home-table th, .home-table td { display: block; width: 100%; }
    .home-table tr { border-bottom: 1px solid var(--line); padding: 6px 0; }
    .home-table tbody th { border: 0; padding: 2px 0; }
    .home-table td { border: 0; padding: 2px 0; }
    .home-table td:nth-child(2)::before { content: "Where: "; color: var(--ink2); }
    .home-table td:nth-child(3)::before { content: "Which way: "; color: var(--ink2); }
    .home-table td:nth-child(4)::before { content: "How sure: "; color: var(--ink2); }
    .link-text { columns: 1; }
  }
</style>
