<script>
  import { fmt, fmtDate } from "../../lib/format.js";
  // Shared chart: 10-year window by default, 20th and 80th percentile lines, keyboard, text readout, table view.
  let { chart } = $props();
  let span = $state(10);
  let idx = $state(null);
  let showTable = $state(false);
  let copied = $state(false);

  let rows = $derived.by(() => {
    const all = chart.rows || [];
    if (span === 0 || !all.length) return all;
    const cut = String(Number(all[all.length - 1][0].slice(0, 4)) - span) + all[all.length - 1][0].slice(4);
    return all.filter((r) => r[0] >= cut);
  });
  let cur = $derived(idx === null ? rows.length - 1 : Math.max(0, Math.min(idx, rows.length - 1)));
  let point = $derived(rows[cur] || null);
  let vals = $derived(rows.map((r) => r[1]).filter((v) => v !== null && v !== undefined));
  let lo = $derived(chart.window_years === 10 ? (chart.p20 ?? (vals.length ? Math.min(...vals) : 0)) : (vals.length ? Math.min(...vals) : 0));
  let hi = $derived(chart.window_years === 10 ? (chart.p80 ?? (vals.length ? Math.max(...vals) : 1)) : (vals.length ? Math.max(...vals) : 1));
  let minY = $derived(vals.length ? Math.min(lo, ...vals) : 0);
  let maxY = $derived(vals.length ? Math.max(hi, ...vals) : 1);
  let pad = $derived(Math.max(0.05, (maxY - minY) * 0.08));
  let y0 = $derived(minY - pad), y1 = $derived(maxY + pad);
  const W = 900, H = 240, L = 48, R = 76, T = 14, B = 26;
  let sx = $derived((i) => L + (rows.length < 2 ? 0 : (i / (rows.length - 1)) * (W - L - R)));
  let sy = $derived((v) => H - B - ((v - y0) / (y1 - y0 || 1)) * (H - T - B));
  let path = $derived.by(() => {
    let d = "", prev = null;
    rows.forEach((r, i) => {
      if (r[1] === null || r[1] === undefined) { prev = null; return; }
      const x = sx(i), y = sy(r[1]);
      const day = prev ? (Date.parse(r[0] + "T00:00:00") - Date.parse(prev[0] + "T00:00:00")) / 86400000 : 0;
      d += (prev && day <= 10 ? "L" : "M") + x.toFixed(1) + " " + y.toFixed(1) + " ";
      prev = r;
    });
    return d;
  });
  let areaLabel = $derived(`${chart.title}. First ${fmt(rows[0]?.[1] ?? null, 2)}${chart.unit}, last ${fmt(rows[rows.length - 1]?.[1] ?? null, 2)}${chart.unit}. Low ${fmt(minY, 2)}, high ${fmt(maxY, 2)}. Left and right arrows move one period, Page Up and Down a year, Home and End the ends.`);
  let valueText = $derived(point ? `${fmtDate(point[0])}: ${fmt(point[1], 2)}${chart.unit}` : "No observation");

  function onKey(e) {
    const n = rows.length;
    if (!n) return;
    if (e.key === "ArrowLeft") { idx = cur - 1; e.preventDefault(); }
    else if (e.key === "ArrowRight") { idx = cur + 1; e.preventDefault(); }
    else if (e.key === "PageDown") { idx = cur - 252; e.preventDefault(); }
    else if (e.key === "PageUp") { idx = cur + 252; e.preventDefault(); }
    else if (e.key === "Home") { idx = 0; e.preventDefault(); }
    else if (e.key === "End") { idx = n - 1; e.preventDefault(); }
    else if (e.key === "Enter" || e.key === " ") { showTable = !showTable; e.preventDefault(); }
  }
  async function copyData() {
    try {
      await navigator.clipboard.writeText("date,value\n" + rows.map((r) => r.join(",")).join("\n"));
      copied = true;
      setTimeout(() => (copied = false), 1500);
    } catch { copied = false; }
  }
</script>

<section class="obj-block" id="main-chart" aria-label="Where does it stand, and which way is it going">
  <div class="block-head">
    <h2>{chart.title}</h2>
    <div class="chart-controls">
      {#each [[2, "2 years"], [5, "5 years"], [10, "10 years"], [0, "All"]] as [n, lab]}
        <button type="button" class={span === n ? "ctrl active" : "ctrl"} onclick={() => { span = n; idx = null; }}>{lab}</button>
      {/each}
    </div>
  </div>
  <div class="chart-focus" tabindex="0" role="slider" aria-label={areaLabel}
       aria-valuemin={minY} aria-valuemax={maxY} aria-valuenow={point?.[1] ?? minY}
       aria-valuetext={valueText} onkeydown={onKey}>
    <svg viewBox="0 0 {W} {H}" class="main-svg" aria-hidden="true">
      <line x1={L} x2={W - R} y1={sy(lo)} y2={sy(lo)} class="pline" />
      <line x1={L} x2={W - R} y1={sy(hi)} y2={sy(hi)} class="pline" />
      <text x={W - R + 6} y={sy(lo) + 4} class="plabel">{fmt(lo, 2)} (20th)</text>
      <text x={W - R + 6} y={sy(hi) + 4} class="plabel">{fmt(hi, 2)} (80th)</text>
      <line x1={L} x2={W - R} y1={H - B} y2={H - B} class="axis" />
      <path d={path} class="series" />
      {#if point}
        <line x1={sx(cur)} x2={sx(cur)} y1={T} y2={H - B} class="cursor" />
        <circle cx={sx(cur)} cy={sy(point[1])} r="3.5" class="cursor-dot" />
      {/if}
      <text x={L} y={H - 6} class="plabel">{fmtDate(rows[0]?.[0])}</text>
      <text x={W - R} y={H - 6} text-anchor="end" class="plabel">{fmtDate(rows[rows.length - 1]?.[0])}</text>
    </svg>
  </div>
  <p class="readout" aria-live="polite">
    {#if point}{fmtDate(point[0])}: {fmt(point[1], 2)}{chart.unit}.{/if}
    {chart.window_years === 10 ? `20th and 80th percentile lines: ${fmt(lo, 2)} and ${fmt(hi, 2)}.` : ""}
  </p>
  <div class="chart-foot">
    <span>Source: {chart.source}. {chart.period}.</span>
    <button type="button" class="ctrl" onclick={() => (showTable = !showTable)}>{showTable ? "Hide table" : "Show as table"}</button>
    <button type="button" class="ctrl" onclick={copyData}>{copied ? "Copied" : "Copy data"}</button>
  </div>
  {#if showTable}
    <div class="table-wrap" style="max-height: 240px">
      <table class="data">
        <thead><tr><th scope="col">Date</th><th scope="col" class="num">Value ({chart.unit})</th></tr></thead>
        <tbody>
          {#each rows.slice(-120).reverse() as r}
            <tr><td>{r[0]}</td><td class="num">{fmt(r[1], 2)}</td></tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/if}
</section>

<style>
  .chart-controls { display: flex; gap: 4px; flex-wrap: wrap; }
  .ctrl {
    min-height: 32px; padding: 3px 10px; font-size: 13px;
    border: 1px solid var(--line); border-radius: 4px; background: var(--panel); color: var(--ink); cursor: pointer;
  }
  .ctrl.active { border-color: var(--ink); background: var(--ice); }
  .chart-focus:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  .main-svg { width: 100%; height: 240px; display: block; }
  .pline { stroke: var(--soft); stroke-width: 1; stroke-dasharray: 3 3; }
  .plabel { font-size: 13px; fill: var(--ink2); }
  .axis { stroke: var(--line); stroke-width: 1; }
  .series { fill: none; stroke: var(--ink); stroke-width: 1.6; }
  .cursor { stroke: var(--accent); stroke-width: 1; stroke-dasharray: 2 2; }
  .cursor-dot { fill: var(--accent); }
  .readout { margin: 4px 0; font-size: 13px; color: var(--ink2); }
  .chart-foot { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; font-size: 13px; color: var(--ink2); }
</style>
