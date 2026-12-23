<script>
  import { fmt, fmtDate, shortName } from "../lib/format.js";

  let { releases, seriesMeta = {} } = $props();

  let pick = $state("all");
  let rows = $derived(releases.rows || []);

  let seriesIds = $derived.by(() => {
    const s = new Set(rows.map((r) => r.series_id));
    return [...s].sort();
  });

  let shown = $derived(
    (pick === "all" ? rows : rows.filter((r) => r.series_id === pick)).slice(0, 160)
  );

  let bench = (notes) => {
    const m = /benchmark=([a-z_]+)/.exec(notes || "");
    return m ? m[1].replace("_", " ") : "";
  };
</script>

<h2 class="sec">Release ledger</h2>
<p class="lede">
  One row per release, append-only. The first value is the number as first published. The expectation is the best of four
  simple benchmarks (naive, mean, drift, seasonal naive) chosen on the prior 24 origins. There is no survey consensus.
  Daily market series get a row only when the value changes. Release dates for BLS and BEA series are approximated by a
  fixed publication lag in this skeleton.
</p>

<div class="controls">
  <label class="small" for="rel-series">Series</label>
  <select id="rel-series" bind:value={pick}>
    <option value="all">All series ({rows.length} rows)</option>
    {#each seriesIds as sid}
      <option value={sid}>{shortName(sid, seriesMeta)} ({sid})</option>
    {/each}
  </select>
  <span class="small">Showing {shown.length} of {releases.rows_total} rows in the full ledger. The export carries the latest {rows.length}.</span>
</div>

<div class="table-wrap">
  <table class="data">
    <thead>
      <tr>
        <th>Release date</th>
        <th>Series</th>
        <th>Period</th>
        <th class="r">First value</th>
        <th class="r">Expectation</th>
        <th class="r">Surprise</th>
        <th>Benchmark</th>
        <th>Tiles</th>
      </tr>
    </thead>
    <tbody>
      {#each shown as r}
        <tr>
          <td>{fmtDate(r.release_date)}</td>
          <td>{shortName(r.series_id, seriesMeta)}</td>
          <td>{r.period_start === r.period_end ? fmtDate(r.period_start) : fmtDate(r.period_start, false) + " to " + fmtDate(r.period_end)}</td>
          <td class="r">{fmt(r.first_value, 2)}</td>
          <td class="r">{fmt(r.prior_expectation, 2)}</td>
          <td class="r">{r.surprise > 0 ? "+" : ""}{fmt(r.surprise, 2)}</td>
          <td>{bench(r.notes)}{#if (r.notes || "").includes("preliminary")} <span class="small">(preliminary)</span>{/if}{#if r.revision_of} <span class="small">(revision)</span>{/if}</td>
          <td class="small">{(r.state_dimensions || []).join(", ")}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>
