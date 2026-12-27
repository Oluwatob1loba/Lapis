<script>
  import { fmt, fmtDate, shortName } from "../lib/format.js";

  let { releases, board = null, seriesMeta = {} } = $props();

  let pick = $state("all");
  let rows = $derived(releases.rows || []);
  let due = $derived(board?.due || []);
  let colLabel = $derived(Object.fromEntries((board?.columns || []).map((c) => [c.id, c.label])));
  let tilesOf = (r) => (r.state_dimensions || []).map((d) => colLabel[d] || d).join(", ");
  let titleOf = (r) => r.series_title || shortName(r.series_id, seriesMeta);

  let seriesIds = $derived.by(() => {
    const s = new Map();
    for (const r of rows) if (!s.has(r.series_id)) s.set(r.series_id, titleOf(r));
    return [...s.entries()].sort((a, b) => a[1].localeCompare(b[1]));
  });

  let shown = $derived(
    (pick === "all" ? rows : rows.filter((r) => r.series_id === pick)).slice(0, 160)
  );

  let bench = (notes) => {
    const m = /benchmark=([a-z_]+)/.exec(notes || "");
    return m ? m[1].replace("_", " ") : "";
  };
</script>

<div class="ref-page">
  <p class="small">Reference</p>
  <h1>What is due and what came out</h1>
  <p class="lede">
    Due next: releases expected in the next seven days and the object each can change. Below that, one row per release,
    append-only. The first value is the number as first published. The expectation is the best of four simple benchmarks
    (naive, mean, drift, seasonal naive) chosen on the prior 24 origins. There is no survey consensus. Daily market series
    get a row only when the value changes.
  </p>

  <h2 class="sub">Due next</h2>
  {#if due.length}
    <ul class="event-list due-list">
      {#each due as d (d.date + d.release)}
        <li>{fmtDate(d.date)} &middot; {d.release} &middot; <a href={d.route}>{d.object}</a></li>
      {/each}
    </ul>
  {:else}
    <p class="small">Nothing is due in the next seven days.</p>
  {/if}

  <h2 class="sub">Came out</h2>
  <div class="controls">
    <label class="small" for="rel-series">Series</label>
    <select id="rel-series" bind:value={pick}>
      <option value="all">All series ({rows.length} rows)</option>
      {#each seriesIds as [sid, title]}
        <option value={sid}>{title}</option>
      {/each}
    </select>
    <span class="small">Showing {shown.length} of {releases.rows_total} rows in the full ledger. The export carries the latest {rows.length}.</span>
  </div>

  <div class="table-wrap">
    <table class="data">
      <thead>
        <tr>
          <th scope="col">Release date</th>
          <th scope="col">Series</th>
          <th scope="col">Period</th>
          <th scope="col" class="num">First value</th>
          <th scope="col" class="num">Expectation</th>
          <th scope="col" class="num">Surprise</th>
          <th scope="col">Benchmark</th>
          <th scope="col">State tiles</th>
        </tr>
      </thead>
      <tbody>
        {#each shown as r (r.release_id + r.release_date)}
          <tr>
            <td>{fmtDate(r.release_date)}</td>
            <td>{titleOf(r)}</td>
            <td>{r.period_start === r.period_end ? fmtDate(r.period_start) : fmtDate(r.period_start, false) + " to " + fmtDate(r.period_end)}</td>
            <td class="num">{fmt(r.first_value, 2)}</td>
            <td class="num">{fmt(r.prior_expectation, 2)}</td>
            <td class="num">{r.surprise > 0 ? "+" : ""}{fmt(r.surprise, 2)}</td>
            <td>{bench(r.notes)}{#if (r.notes || "").includes("preliminary")} <span class="small">(preliminary)</span>{/if}{#if r.revision_of} <span class="small">(revision)</span>{/if}</td>
            <td class="small">{tilesOf(r)}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
</div>

<style>
  .due-list { list-style: none; margin: 0 0 10px; padding: 0; }
  .due-list li { padding: 4px 0; border-bottom: 1px solid var(--line); font-size: 13px; }
</style>
