<script>
  // The record behind one number: #/series/<series_id>. Shown as a panel over the page.
  import { fmt, fmtDate } from "../lib/format.js";

  let { series, seriesId } = $props();
</script>

<div class="series-panel" role="dialog" aria-label="Series record">
  <div class="sp-head">
    <h1>{series ? series.title : "Series record"}</h1>
    <a class="sp-close" href="#/">Close</a>
  </div>
  {#if series}
    <dl class="sp-fields">
      <dt>Series record</dt><dd class="mono">{series.id}</dd>
      <dt>What it is</dt><dd>{series.title}</dd>
      <dt>Units</dt><dd>{series.units || "n/a"}</dd>
      <dt>Frequency</dt><dd>{series.freq || "n/a"}</dd>
      <dt>Source</dt><dd>{series.source || "n/a"}</dd>
      <dt>Source key</dt><dd class="mono">{series.source_series_id || "n/a"}</dd>
      <dt>Latest value</dt><dd>{series.latest ? fmt(series.latest[1], 2) : "n/a"}</dd>
      <dt>Latest date</dt><dd>{series.latest ? fmtDate(series.latest[0]) : "n/a"}</dd>
      <dt>Revision class</dt><dd>{series.revision_class || "n/a"}</dd>
      <dt>Vintage mode</dt><dd>{series.vintage_mode || "n/a"}</dd>
      <dt>Stored observations</dt><dd>{series.observations ? series.observations.length : 0}</dd>
      {#if series.note}<dt>Note</dt><dd>{series.note}</dd>{/if}
    </dl>
  {:else}
    <p>No series record matches {seriesId}.</p>
  {/if}
</div>

<style>
  .series-panel { border: 1px solid var(--line); border-radius: 3px; padding: 14px 16px; margin: 12px 0; background: var(--bg2); max-width: 720px; }
  .sp-head { display: flex; justify-content: space-between; gap: 12px; align-items: baseline; }
  .sp-head h1 { margin: 0; font-size: 22px; }
  .sp-fields { display: grid; grid-template-columns: max-content 1fr; gap: 4px 16px; margin: 10px 0 0; }
  .sp-fields dt { font-weight: 600; }
  .sp-fields dd { margin: 0; overflow-wrap: anywhere; }
  .mono { font-family: var(--mono); font-size: 13px; }
</style>
