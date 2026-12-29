<script>
  // The board: places as rows, the five state tiles as columns (03_EXPERIENCE_SPEC section 3).
  // Step 8d: hover or focus on a cell fills the side card with that page's anchor box.
  import { fmtDate } from "../lib/format.js";
  import { OBJECTS } from "../lib/routes.js";
  import SideCard from "./map/SideCard.svelte";

  let { board, pins = [], library = null } = $props();

  let status = $derived(board.status || {});
  let places = $derived(board.places || []);
  let columns = $derived(board.columns || []);
  let colLabel = $derived(Object.fromEntries(columns.map((c) => [c.id, c.label])));
  let strip = $derived(board.strip || []);
  let other = $derived(board.other_objects || []);
  let cameOut = $derived(board.came_out || []);
  let due = $derived(board.due || []);
  let pinRows = $derived(
    (pins || []).map((p) => {
      const o = OBJECTS.find((x) => x.id === p.id);
      return o ? { id: p.id, title: p.title || o.title, href: "#/" + o.path } : null;
    }).filter(Boolean)
  );

  let lateWord = $derived(status.inputs_late === 1 ? "1 input late" : `${status.inputs_late ?? 0} inputs late`);
  let objectWord = $derived(status.objects_live === 1 ? "1 live" : `${status.objects_live} live`);

  let nodesById = $derived(Object.fromEntries((library?.nodes || []).map((n) => [n.id, n])));
  let linksById = $derived(Object.fromEntries((library?.links || []).map((l) => [l.id, l])));
  let pageByRoute = $derived(Object.fromEntries(Object.values(library?.pages || {}).map((p) => [p.route, p])));
  let emptyMap = { columns: [], links: [], anchor: null };

  let peekRoute = $state(null);
  let peekPage = $derived(peekRoute ? pageByRoute[peekRoute] || null : null);
  let peekHeld = $derived(peekPage?.anchor && nodesById[peekPage.anchor] ? peekPage.anchor : null);
  let peekMap = $derived(peekPage || emptyMap);
  let emptyText = $derived(
    !peekRoute ? "Hover or focus a cell to see the box at the head of that page."
    : peekHeld ? ""
    : peekPage ? "This page has no anchor box. Open it to see its figures."
    : "No map is stored for this page yet."
  );
  function peek(route) { peekRoute = route; }
  function unpeek(route) { if (peekRoute === route) peekRoute = null; }
</script>

<div class="board-page">
  <h1 class="sr-only">Lapis board</h1>
  <p class="tagline">
    Where things stand, from free public data. No advice and no forecasts.
    <a href="#/method">How to read this</a>
  </p>

  <p class="board-status">
    Read on {fmtDate(board.as_of)}. {lateWord}. {status.places} places. {status.objects_total} objects:
    {objectWord}, {status.objects_not_built} not built.
    <span class="status-links"><a href="#/calendar">What came out</a> | <a href="#/calendar">What is due</a></span>
  </p>

  <div class="board-stage">
    <div class="board-main">
      <table class="board-table" aria-label="State table">
        <thead>
          <tr>
            <th scope="col" class="corner"><span class="sr-only">Place</span></th>
            {#each columns as col (col.id)}
              <th scope="col">{col.label}</th>
            {/each}
          </tr>
        </thead>
        <tbody>
          {#each places as place (place.id)}
            <tr data-place={place.id}>
              <th scope="row" class="place-name"><a href={place.route}>{place.name}</a></th>
              {#each place.cells as cell (cell.column)}
                <td class="bcell {cell.state}" data-col={cell.column}
                    onmouseenter={() => peek(cell.route)}
                    onmouseleave={() => unpeek(cell.route)}>
                  <a href={cell.route} onfocus={() => peek(cell.route)} onblur={() => unpeek(cell.route)}>
                    <span class="cell-q">{colLabel[cell.column] || cell.column}</span>
                    <span class="cell-word">{cell.word}{#if cell.word2}, {cell.word2}{/if}</span>
                    {#if cell.state === "live"}
                      <span class="cell-input">{cell.input} {cell.value}, {cell.horizon}</span>
                      {#if cell.since}<span class="cell-since">{cell.since}</span>{/if}
                      {#if cell.badges && cell.badges.length}
                        <span class="cell-badges">
                          {#each cell.badges as b (b.kind)}<span class="state-badge {b.kind}">{b.text}</span>{/each}
                        </span>
                      {/if}
                    {/if}
                  </a>
                </td>
              {/each}
            </tr>
          {/each}
        </tbody>
      </table>
      <p class="small board-note">{board.note}</p>

      <div class="board-strip" aria-label="Other objects">
        {#each strip as s (s.id)}
          <a href={s.route} class="strip-card {s.state}">
            <span class="strip-name">{s.name}</span>
            <span class="strip-word">{s.word}</span>
          </a>
        {/each}
      </div>
    </div>

    <div class="board-card">
      <SideCard library={library || { pages: {}, nodes: [], links: [] }} {nodesById} {linksById}
                map={peekMap} held={peekHeld} focused={null} lineFocus={null} readOnly empty={emptyText} />
    </div>
  </div>

  <section class="second-screen">
    <h2>Other objects</h2>
    <ul class="other-list">
      {#each other as o (o.id)}
        <li>
          <a href={o.route}>{o.title}</a>
          <span class="small">{o.place}</span>
          <span class="state-word">{o.word}</span>
          {#if o.note}<span class="small num">{o.note}</span>{/if}
        </li>
      {/each}
    </ul>

    <div class="two-col">
      <section>
        <h2>What came out in the last seven days</h2>
        {#if cameOut.length}
          <ul class="event-list">
            {#each cameOut as c (c.date + c.release)}
              <li>{fmtDate(c.date)} {c.release} {c.value} &middot; <a href={c.route}>{c.object}</a></li>
            {/each}
          </ul>
        {:else}
          <p class="small">Nothing in the last seven days.</p>
        {/if}
      </section>
      <section>
        <h2>What is due in the next seven days</h2>
        {#if due.length}
          <ul class="event-list">
            {#each due as d (d.date + d.release)}
              <li>{fmtDate(d.date)} {d.release} &middot; <a href={d.route}>{d.object}</a></li>
            {/each}
          </ul>
        {:else}
          <p class="small">Nothing in the next seven days.</p>
        {/if}
      </section>
    </div>

    {#if pinRows.length}
      <section class="pins">
        <h2>Your pins, saved on this device</h2>
        <ul class="event-list">
          {#each pinRows as p (p.id)}
            <li><a href={p.href}>{p.title}</a></li>
          {/each}
        </ul>
      </section>
    {/if}
  </section>
</div>

<style>
  .board-page { padding-bottom: 24px; }
  .tagline { margin: 0 0 4px; font-size: 17px; color: var(--ink); }
  .board-status { margin: 0 0 14px; font-size: 13px; color: var(--soft); }
  .status-links { margin-left: 8px; white-space: nowrap; }
  .board-stage { display: grid; grid-template-columns: minmax(0, 1fr) 348px; gap: 24px; align-items: start; }
  .board-main { min-width: 0; }
  .board-card { position: sticky; top: 16px; }
  .board-card :global(.rail) { height: auto; max-height: 660px; }
  .board-table { width: 100%; border-collapse: collapse; margin: 0 0 6px; table-layout: fixed; }
  .board-table th, .board-table td { border-bottom: 1px solid var(--line); vertical-align: top; text-align: left; }
  .board-table thead th { font-size: 13px; font-weight: 600; color: var(--soft); padding: 6px 8px; }
  .board-table thead th.corner { width: 112px; }
  .board-table tbody th { padding: 10px 8px 10px 0; font-size: 15px; }
  .bcell { padding: 0; }
  .bcell a { display: block; padding: 10px 8px; min-height: 24px; text-decoration: none; color: var(--ink); border-radius: 4px; }
  .bcell a:hover { background: var(--ice); }
  .bcell a:focus-visible { outline: 2px solid var(--blue); outline-offset: -2px; }
  .cell-q { display: none; }
  .cell-word { display: block; font-size: 15px; font-weight: 600; }
  .bcell.not_built .cell-word { color: var(--soft); font-weight: 400; }
  .cell-input, .cell-since { display: block; font-size: 13px; color: var(--soft); line-height: 1.4; }
  .cell-badges { display: block; margin-top: 2px; }
  .board-note { margin: 4px 0 14px; color: var(--soft); }
  .board-strip { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 0 0 18px; }
  .strip-card { display: flex; justify-content: space-between; gap: 8px; align-items: baseline; border: 1px solid var(--line); border-radius: 4px; padding: 8px 10px; text-decoration: none; color: var(--ink); background: var(--panel); }
  .strip-card:hover { border-color: var(--blue); }
  .strip-name { font-weight: 600; font-size: 15px; }
  .strip-word { font-size: 13px; color: var(--soft); }
  .second-screen h2 { margin: 22px 0 8px; font-size: 25px; font-weight: 600; line-height: 1.2; }
  .other-list, .event-list { list-style: none; margin: 0; padding: 0; }
  .other-list li, .event-list li { padding: 5px 0; border-bottom: 1px solid var(--line); font-size: 15px; }
  .other-list .state-word { margin-left: 6px; }
  .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
  .sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0; }

  @media (max-width: 1080px) {
    .board-stage { grid-template-columns: minmax(0, 1fr); }
    .board-card { position: static; }
  }

  @media (max-width: 700px) {
    .board-table, .board-table tbody, .board-table tr, .board-table th, .board-table td { display: block; width: 100%; }
    .board-table thead { display: none; }
    .board-table tbody tr { border: 1px solid var(--line); border-radius: 4px; margin-bottom: 10px; padding: 6px 10px; }
    .board-table tbody th { padding: 4px 0 6px; border-bottom: 1px solid var(--line); }
    .bcell { border-bottom: 1px solid var(--line); }
    .bcell:last-child { border-bottom: 0; }
    .bcell a { display: grid; grid-template-columns: 1fr auto; column-gap: 10px; padding: 7px 0; }
    .cell-q { display: block; grid-column: 1 / -1; font-size: 13px; color: var(--soft); }
    .cell-word { grid-column: 1; }
    .cell-input { grid-column: 2; text-align: right; }
    .cell-since { grid-column: 1 / -1; }
    .board-strip { grid-template-columns: 1fr 1fr; }
    .two-col { grid-template-columns: 1fr; gap: 0; }
  }
</style>
