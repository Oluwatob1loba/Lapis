<script>
  import { fmtDate, fmtDateTime, inputValue, featureSummary, shortName } from "../lib/format.js";

  let { tile, rule = null, seriesMeta = {}, prov = null, annotate = (s) => s, onClose, bench = null } = $props();

  const TRIAL = {
    "US.T1.GROWTH_SLACK": "RT-US-001",
    "US.T2.INFLATION": "RT-US-002",
    "US.T3.POLICY_LIQUIDITY": "RT-US-003",
    "US.T4.EXTERNAL": "RT-US-004",
    "US.T5.MARKET_PRICING": "RT-US-005",
    "US.D1.CURVE_REGIME": "RT-US-006",
  };

  let ev = $derived(tile.evidence || {});
  let inputs = $derived(ev.inputs || []);
  let ragged = $derived(ev.ragged_edge || null);
  let ruleText = $derived(rule ? rule.text : tile.text || "");
  let pct = (x) => (x === null || x === undefined ? "n/a" : Math.round(x * 100) + "%");
  let benchRows = $derived(bench && bench.labels ? Object.entries(bench.labels) : []);

  function onKey(e) {
    if (e.key === "Escape") onClose && onClose();
  }
</script>

<svelte:window onkeydown={onKey} />

<div class="modal-back" role="presentation" onclick={(e) => e.target === e.currentTarget && onClose && onClose()}>
  <div class="modal" role="dialog" aria-label="Rule and inputs">
    <button class="modal-close" onclick={() => onClose && onClose()}>Close</button>
    <div class="rid">{tile.rule_id} &middot; version {tile.rule_version} &middot; {tile.title}</div>
    <h3>{tile.label}{#if tile.sublabel} <span style="font-weight:400; color:var(--ink-2)">/ {tile.sublabel}</span>{/if}{#if tile.sublabel_window} <span class="small" style="font-weight:400">({tile.sublabel_window})</span>{/if}</h3>
    <div class="small">State date {tile.as_of}. Data cutoff {tile.data_cutoff}. Computed {fmtDateTime(tile.computed_at)}.</div>

    <h3 class="sub">What the rule does</h3>
    <p>{@html annotate(ruleText)}</p>
    {#if ev.breadth}
      <p class="small">{@html annotate("Breadth: " + ev.breadth + ".")}</p>
    {/if}

    <h3 class="sub">Inputs used in this record</h3>
    <table>
      <thead>
        <tr><th>Input</th><th>Last obs</th><th class="r">Value</th><th>Feature</th></tr>
      </thead>
      <tbody>
        {#each inputs as i}
          <tr>
            <td>{shortName(i.series_id, seriesMeta)}<br /><span class="small">{i.series_id}</span></td>
            <td>{fmtDate(i.obs_date)}</td>
            <td class="r">{inputValue(i, seriesMeta)}</td>
            <td>{featureSummary(i.feature)}</td>
          </tr>
        {/each}
      </tbody>
    </table>

    {#if ev.missing && ev.missing.length}
      <p class="small">Missing inputs: {ev.missing.map((m) => `${shortName(m, seriesMeta)} (${m})`).join(", ")}.</p>
      {#if ev.missing_reasons}
        {#each Object.entries(ev.missing_reasons) as [sid, reason]}
          <p class="small">{shortName(sid, seriesMeta)}: {reason}{ev.gap_months && ev.gap_months[sid] ? ` (${ev.gap_months[sid]})` : ""}.</p>
        {/each}
      {/if}
    {/if}
    {#if ev.veto}
      <p class="small">Veto active: the Sahm rule is at or above 0.50 pp.</p>
    {/if}

    {#if ragged}
      <h3 class="sub">Ragged edge</h3>
      <table>
        <thead>
          <tr><th>Input</th><th>Period end</th><th>Date basis</th><th class="r">Age, days</th><th>Lag, days</th><th>Interval</th><th>Grace</th><th class="r">Stale after</th><th>Stale</th></tr>
        </thead>
        <tbody>
          {#each ragged.inputs as r}
            <tr>
              <td>{shortName(r.series_id, seriesMeta)}</td>
              <td>{r.period_end || "n/a"}</td>
              <td>{r.published_basis || "n/a"}</td>
              <td class="r">{r.age_days}</td>
              <td>{r.lag_days === null || r.lag_days === undefined ? "n/a" : `${r.lag_days} (${r.lag_basis})`}</td>
              <td>{r.release_interval_days ?? "n/a"}</td>
              <td>{r.grace_days ?? "n/a"}</td>
              <td class="r">{r.stale_after_days ?? "n/a"}</td>
              <td>{r.stale ? "yes" + (r.stale_reason ? ` (${r.stale_reason})` : "") : "no"}</td>
            </tr>
          {/each}
        </tbody>
      </table>
      <p class="small">Oldest input is {ragged.oldest_input_age_days} days old; {ragged.stale_count} stale. A series is stale when its age from the period end is more than its publication lag plus release interval plus grace (D-048). A derived series is stale when any parent is stale.</p>
    {/if}

    {#if bench && bench.sample && bench.sample.months}
      <h3 class="sub">Against naive benchmarks</h3>
      <p class="small">
        {bench.sample.months} monthly records from {fmtDate(bench.sample.start)} to {fmtDate(bench.sample.end)}.
        {#if bench.sample.months_missing_an_input}
          In {bench.sample.months_missing_an_input} of them at least one input was missing.
        {/if}
        {bench.vintage_policy}
      </p>
      <table>
        <thead><tr><th>Label</th><th class="r">Months</th><th class="r">Share</th></tr></thead>
        <tbody>
          {#each benchRows as [lab, v]}
            <tr><td>{lab}</td><td class="r">{v.count}</td><td class="r">{pct(v.share)}</td></tr>
          {/each}
        </tbody>
      </table>
      <div class="kvline"><span class="k">Repeat last label</span><span class="v">{pct(bench.persistence_share)} of months (flip rate {pct(bench.flip_rate)})</span></div>
      <div class="kvline"><span class="k">Always {bench.modal_label}</span><span class="v">{pct(bench.modal_share)} of months</span></div>
      <div class="kvline"><span class="k">Runs</span><span class="v">{bench.runs.count} runs, median {bench.runs.median_months} months, longest {bench.runs.max_months}</span></div>
      <div class="kvline"><span class="k">Hit rate after a change</span><span class="v">{bench.hit_rate.rate === null ? "n/a" : pct(bench.hit_rate.rate)} ({bench.hit_rate.hits} of {bench.hit_rate.n}; {bench.n_flips ?? 0} flips, {bench.n_flat ?? 0} flat)</span></div>
      <div class="kvline"><span class="k">Chance rate</span><span class="v">{bench.chance_rate === null || bench.chance_rate === undefined ? "n/a" : pct(bench.chance_rate) + " (5th to 95th percentile " + pct(bench.chance_p05) + " to " + pct(bench.chance_p95) + "%)"}</span></div>
      <p class="small">
        After a label change, the hit rate is the share of times the reference feature ({bench.hit_rate.reference_feature})
        moved in the same direction over the next {bench.hit_rate.horizon_months} months. A flat reading counts as a miss.
        The chance rate shuffles the feature's own monthly changes {bench.chance_runs || 1000} times with a fixed seed.
        {bench.chance_caption || "Describes how labels behaved. It is not a forecast score."}
        Reported as it is; no threshold was tuned to improve these numbers.
      </p>
    {/if}

    <h3 class="sub">Freeze and trial</h3>
    <div class="kvline"><span class="k">Rule hash</span><span class="v">{tile.rule_sha256}</span></div>
    <div class="kvline"><span class="k">Trial row</span><span class="v">{TRIAL[tile.rule_id] || "n/a"} {bench && bench.sample && bench.sample.months ? "(evaluated: benchmark report, not a pass or fail)" : "(planned, not run)"}</span></div>
    <div class="kvline"><span class="k">Definition</span><span class="v">docs/12_round4_us_state_rules.md</span></div>
    <p class="small">A change to any threshold, window or label map creates a new rule version and a new trial row. The old version stays on the site.</p>

    {#if prov && prov.inputs}
      <h3 class="sub">Sources</h3>
      <table>
        <thead><tr><th>Series</th><th>Source</th><th>Units</th><th>Revision class</th><th>Vintage</th></tr></thead>
        <tbody>
          {#each prov.inputs as p}
            <tr>
              <td>{shortName(p.series_id, seriesMeta)}</td>
              <td>{p.source || "n/a"}</td>
              <td>{p.units || "n/a"}</td>
              <td>{p.revision_class || "n/a"}</td>
              <td>{p.vintage || "n/a"}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    {/if}
  </div>
</div>
