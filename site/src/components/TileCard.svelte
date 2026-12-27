<script>
  import HistoryStrip from "./HistoryStrip.svelte";
  import { fmtDate, fmtDateTime, inputValue, polClass, shortName, featureSummary, tileRead } from "../lib/format.js";

  let { tile, seriesMeta = {}, prov = null, annotate = (s) => s, onRule, bench = null } = $props();

  let ev = $derived(tile.evidence || {});
  let read = $derived(tileRead(tile, seriesMeta));
  let missing = $derived(ev.missing || []);
  let ragged = $derived((ev.ragged_edge && ev.ragged_edge.inputs) || []);
  let late = $derived(ragged.filter((r) => r.stale));
  let scoreText = (s) => (s === 1 ? "+1" : s === -1 ? "\u22121" : s === 0 ? "0" : "\u00b7");
  let pct = (x) => (x === null || x === undefined ? "n/a" : Math.round(x * 100) + "%");
</script>

<article class="tile" id={"tile-" + tile.id}>
  <div class="tile-head">
    <span class="tile-title">{tile.title}</span>
    <span class="tile-date">as of {fmtDate(tile.as_of)}</span>
  </div>

  <div class="tile-label">
    <span class="lab {polClass(tile.label)}">{tile.label}</span>
    {#if tile.sublabel}
      <span class="sub {polClass(tile.sublabel)}">{tile.sublabel}</span>
    {/if}
    {#if tile.sublabel_window}
      <span class="subnote">{tile.sublabel_window}</span>
    {/if}
  </div>

  {#if late.length && late.length < ragged.length}
    <div class="late-badge">{late.length} of {ragged.length} inputs late: {late.map((r) => shortName(r.series_id, seriesMeta)).join(", ")}</div>
  {/if}

  <div class="tile-read">{read}</div>

  <HistoryStrip {tile} {bench} />

  {#if bench && bench.sample && bench.sample.months}
    <div class="benchline">
      {bench.sample.months} months since {bench.sample.start.slice(0, 4)}. Naive benchmarks: repeat last label {pct(bench.persistence_share)},
      always {bench.modal_label} {pct(bench.modal_share)}, hit rate after a change {bench.hit_rate.rate === null ? "n/a" : pct(bench.hit_rate.rate)} (n={bench.hit_rate.n}).
    </div>
  {/if}

  <table class="inputs">
    <thead>
      <tr>
        <th>Input</th>
        <th>Last obs</th>
        <th class="r">Value</th>
        <th>Feature</th>
        <th class="r">Score</th>
      </tr>
    </thead>
    <tbody>
      {#each ev.inputs || [] as i}
        <tr>
          <td>{shortName(i.series_id, seriesMeta)}</td>
          <td>{fmtDate(i.obs_date)}</td>
          <td class="r">{inputValue(i, seriesMeta)}</td>
          <td>{featureSummary(i.feature)}</td>
          <td class="r"><span class="sc sc-{i.score === null ? 'N' : i.score}">{scoreText(i.score)}</span></td>
        </tr>
      {/each}
    </tbody>
  </table>

  {#if missing.length}
    <div class="small" style="margin-bottom:6px">
      Missing: {missing.map((m) => shortName(m, seriesMeta)).join(", ")}.
      {#if ev.stale}All inputs stale.{/if}
    </div>
  {/if}

  <details class="prov">
    <summary>Provenance and timing</summary>
    <div class="kvline"><span class="k">Rule</span><span class="v">{tile.rule_id} v{tile.rule_version}</span></div>
    <div class="kvline"><span class="k">Rule hash</span><span class="v">{tile.rule_sha256}</span></div>
    <div class="kvline"><span class="k">State date</span><span class="v">{tile.as_of}</span></div>
    <div class="kvline"><span class="k">Data cutoff</span><span class="v">{tile.data_cutoff}</span></div>
    <div class="kvline"><span class="k">Computed</span><span class="v">{fmtDateTime(tile.computed_at)}</span></div>
    {#if ev.ragged_edge}
      <div class="kvline"><span class="k">Oldest input</span><span class="v">{ev.ragged_edge.oldest_input_age_days} days; stale inputs: {ev.ragged_edge.stale_count}</span></div>
    {/if}
    {#if prov && prov.inputs}
      <table>
        <thead>
          <tr><th>Series</th><th>Source</th><th>Revision</th><th>Vintage</th></tr>
        </thead>
        <tbody>
          {#each prov.inputs as p}
            <tr>
              <td>{shortName(p.series_id, seriesMeta)}</td>
              <td>{p.source || "n/a"}</td>
              <td>{p.revision_class || "n/a"}</td>
              <td>{p.vintage || "n/a"}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    {/if}
  </details>

  <div class="tile-foot">
    <button class="btn" onclick={() => onRule && onRule(tile)}>Open rule and inputs</button>
    {#if missing.length}
      <span class="note">{missing.length} input{missing.length > 1 ? "s" : ""} missing</span>
    {:else if ev.stale}
      <span class="note">stale inputs</span>
    {/if}
  </div>
</article>
