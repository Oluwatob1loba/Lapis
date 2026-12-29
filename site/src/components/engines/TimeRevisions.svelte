<script>
  // Shared engine: ten years of each figure, first published against latest, gaps stay gaps.
  import MainChart from "../object/MainChart.svelte";
  import { fmt, fmtDate } from "../../lib/format.js";

  let { obj, data = null, revisions = null } = $props();

  const SERIES = [
    { key: "UST_10Y", src: "curve", label: "10-year yield" },
    { key: "UST_2Y", src: "curve", label: "2-year yield" },
    { key: "UST_10Y_REAL", src: "parts", label: "Real 10-year" },
    { key: "BREAKEVEN_10Y", src: "parts", label: "Inflation part" },
    { key: "RN_10Y", src: "parts", label: "Expected Fed path" },
    { key: "TERM_PREM_10Y", src: "parts", label: "Term premium" },
  ];
  let sel = $state(0);
  let span = $state(10);

  let dates = $derived(data?.dates || []);
  let N = $derived(Math.max(0, dates.length - 1));
  let s = $derived(SERIES[sel]);
  let raw = $derived(data ? (s.src === "curve" ? data.curve?.[s.key] : data.parts?.[s.key]) || [] : []);
  let start = $derived(span === 10 ? 0 : Math.max(0, N - (span === 2 ? 104 : 260)));
  let vals = $derived.by(() => {
    const out = [];
    for (let i = start; i <= N; i++) {
      const v = raw[i];
      out.push(v === null || v === undefined ? null : Number(v));
    }
    return out;
  });
  let nums = $derived(vals.filter((v) => v !== null));
  let lastV = $derived(nums.length ? nums[nums.length - 1] : null);
  let lastI = $derived.by(() => {
    for (let i = vals.length - 1; i >= 0; i--) if (vals[i] !== null) return i;
    return -1;
  });
  let lastDate = $derived(lastI >= 0 ? dates[start + lastI] : null);
  let W = 900, H = 230, L = 52, R = 18, T = 14, B = 28;
  let lo = $derived(nums.length ? Math.min(...nums) - 0.15 : 0);
  let hi = $derived(nums.length ? Math.max(...nums) + 0.15 : 1);
  let sx = $derived((i) => L + (vals.length < 2 ? 0 : (i * (W - L - R)) / (vals.length - 1)));
  let sy = $derived((v) => H - B - ((v - lo) / (hi - lo || 1)) * (H - T - B));
  let path = $derived.by(() => {
    let d = "", pen = false;
    vals.forEach((v, i) => {
      if (v === null) { pen = false; return; }
      d += (pen ? "L" : "M") + sx(i).toFixed(1) + " " + sy(v).toFixed(1) + " ";
      pen = true;
    });
    return d;
  });
  let rev = $derived(obj.revisions || revisions || null);
  let revText = $derived((obj.certainty || []).find((c) => c.label === "revisions")?.text || "");
  let grid = $derived([0, 0.25, 0.5, 0.75, 1].map((f) => lo + (hi - lo) * f));
  let tableRows = $derived.by(() => {
    const out = [];
    for (let i = vals.length - 1; i >= 0; i--) {
      if (vals[i] !== null) out.push([dates[start + i], vals[i]]);
    }
    return out;
  });
</script>

{#if obj.main_chart}
  <MainChart chart={obj.main_chart} />
{/if}

{#if dates.length}
  <div class="weekly">
    <h3>Ten years of each rate, weekly</h3>
    <div class="ctl">
      <label for="tr-series">Figure</label>
      <select id="tr-series" bind:value={sel}>
        {#each SERIES as x, i (x.key)}
          <option value={i}>{x.label}</option>
        {/each}
      </select>
      {#each [[2, "2 years"], [5, "5 years"], [10, "10 years"]] as [n, lab]}
        <button type="button" class="pill" aria-pressed={span === n} onclick={() => (span = n)}>{lab}</button>
      {/each}
    </div>
    <svg viewBox="0 0 {W} {H}" class="tr-svg" role="img"
         aria-label="{s.label}, {span} years. Last {fmt(lastV, 2)} percent on {fmtDate(lastDate)}. Lowest {fmt(nums.length ? Math.min(...nums) : null, 2)}, highest {fmt(nums.length ? Math.max(...nums) : null, 2)}.">
      {#each grid as t (t)}
        <path class="g" d="M{L} {sy(t).toFixed(1)}H{W - R}" />
        <text x="0" y={(sy(t) + 4).toFixed(1)}>{fmt(t, 2)}%</text>
      {/each}
      <path d={path} fill="none" class="line" />
    </svg>
    <p class="say">
      {s.label}: last {fmt(lastV, 2)}% on {fmtDate(lastDate)}. Lowest {fmt(nums.length ? Math.min(...nums) : null, 2)}%,
      highest {fmt(nums.length ? Math.max(...nums) : null, 2)}% over the window. Weekly last stored observation; gaps stay gaps.
    </p>
    <details class="eng-table">
      <summary>Show {s.label} as a table</summary>
      <div class="table-wrap">
        <table class="data">
          <thead><tr><th scope="col">Week</th><th scope="col" class="num">{s.label}, percent</th></tr></thead>
          <tbody>
            {#each tableRows as r (r[0])}
              <tr><td>{fmtDate(r[0])}</td><td class="num">{fmt(r[1], 2)}</td></tr>
            {/each}
          </tbody>
        </table>
      </div>
    </details>
  </div>
{/if}

<div class="rev-block">
  <h3>First published against latest</h3>
  {#if rev}
    <p><b>{rev.label}</b> {rev.detail}</p>
    {#if rev.note}<p class="small">{rev.note}</p>{/if}
    {#if rev.vintage_values_exported === false}
      <p class="small">First-published values are kept locally and are not on the public site. Only the label, flags and counts are published here.</p>
    {/if}
  {:else if revText}
    <p>{revText}</p>
  {:else}
    <p class="small">No revision summary is stored for this page.</p>
  {/if}
  {#if revText && rev}<p class="small">{revText}</p>{/if}
</div>

<style>
  .weekly { margin-top: 18px; }
  h3 { font-size: 16px; font-weight: 600; margin: 0 0 8px; }
  .ctl { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 8px; }
  .ctl label { font-size: 14px; color: var(--ink-2); }
  .ctl select { border: 1px solid var(--line); border-radius: 4px; padding: 6px 8px; background: var(--panel); color: var(--ink); min-height: 36px; }
  .pill {
    border: 1px solid var(--line); background: var(--panel); color: var(--ink); border-radius: 20px;
    padding: 7px 12px; font-size: 14px; cursor: pointer; min-height: 36px;
  }
  .pill:hover { border-color: var(--blue); }
  .pill[aria-pressed="true"] { background: var(--navy); color: #fff; border-color: var(--navy); }
  .tr-svg { display: block; width: 100%; height: auto; }
  .tr-svg text { font-size: 13px; fill: var(--soft); }
  .tr-svg .g { stroke: var(--line); stroke-width: 1; }
  .tr-svg .line { stroke: var(--blue); stroke-width: 2.4; }
  .say { font-size: 14px; color: var(--ink-2); margin: 6px 0; max-width: 78ch; }
  .eng-table { margin-top: 8px; font-size: 14px; }
  .eng-table summary { cursor: pointer; color: var(--blue); }
  .eng-table .table-wrap { max-height: 320px; margin-top: 8px; }
  .rev-block { margin-top: 18px; border-top: 1px solid var(--line); padding-top: 14px; }
  .rev-block p { margin: 0 0 8px; max-width: 78ch; }
  .small { font-size: 13px; color: var(--soft); }
</style>
