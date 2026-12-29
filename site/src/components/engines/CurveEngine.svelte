<script>
  // Rates curve engine: rates by length of loan on any stored week, against today.
  import { onDestroy } from "svelte";
  import { fmt, fmtDate } from "../../lib/format.js";

  let { data, obj } = $props();
  const TENORS = ["UST_3M", "UST_6M", "UST_1Y", "UST_2Y", "UST_3Y", "UST_5Y", "UST_7Y", "UST_10Y", "UST_20Y", "UST_30Y"];
  const LABELS = ["3 mo", "6 mo", "1 yr", "2", "3", "5", "7", "10", "20", "30 yr"];
  const W = 900, H = 320, L = 56, R = 112, T = 18, B = 40;

  let dates = $derived(data.dates || []);
  let curve = $derived(data.curve || {});
  let N = $derived(Math.max(0, dates.length - 1));
  let idxOverride = $state(null);
  let idx = $derived(idxOverride === null ? Math.max(0, dates.length - 53) : Math.max(0, Math.min(idxOverride, N)));
  function setIdx(v) { idxOverride = Math.max(0, Math.min(v, N)); }

  function val(t, i) {
    const a = curve[t];
    const v = a ? a[i] : null;
    return v === null || v === undefined ? null : Number(v);
  }
  let todayVals = $derived(TENORS.map((t) => val(t, N)));
  let thenVals = $derived(TENORS.map((t) => val(t, idx)));

  let lowest = $derived.by(() => {
    let best = 0, bestV = Infinity;
    for (let i = 0; i <= N; i++) {
      const a = val("UST_10Y", i), b = val("UST_2Y", i);
      if (a === null || b === null) continue;
      if (a - b < bestV) { bestV = a - b; best = i; }
    }
    return best;
  });
  let lowest10 = $derived.by(() => {
    let best = 0, bestV = Infinity;
    for (let i = 0; i <= N; i++) {
      const a = val("UST_10Y", i);
      if (a === null) continue;
      if (a < bestV) { bestV = a; best = i; }
    }
    return best;
  });
  let jumps = $derived([
    ["3 months ago", Math.max(0, N - 13)],
    ["1 year ago", Math.max(0, N - 52)],
    ["Most inverted week", lowest],
    ["Lowest 10-year week", lowest10],
  ]);

  let allVals = $derived([...todayVals, ...thenVals].filter((v) => v !== null));
  let lo = $derived.by(() => {
    if (!allVals.length) return 0;
    const mn = Math.min(...allVals), mx = Math.max(...allVals);
    const pad = Math.max(0.15, (mx - mn) * 0.12);
    return Math.floor((mn - pad) * 2) / 2;
  });
  let hi = $derived.by(() => {
    if (!allVals.length) return 1;
    const mn = Math.min(...allVals), mx = Math.max(...allVals);
    const pad = Math.max(0.15, (mx - mn) * 0.12);
    return Math.ceil((mx + pad) * 2) / 2;
  });
  let sx = $derived((i) => L + (i * (W - L - R)) / 9);
  let sy = $derived((v) => H - B - ((v - lo) / (hi - lo || 1)) * (H - T - B));
  let ticks = $derived.by(() => {
    const out = [];
    for (let k = 0; k <= 4; k++) out.push(lo + ((hi - lo) * k) / 4);
    return out;
  });
  function linePath(vals) {
    let d = "", pen = false;
    vals.forEach((v, i) => {
      if (v === null || v === undefined) { pen = false; return; }
      d += (pen ? "L" : "M") + sx(i).toFixed(1) + " " + sy(v).toFixed(1) + " ";
      pen = true;
    });
    return d;
  }
  let pathThen = $derived(linePath(thenVals));
  let pathToday = $derived(linePath(todayVals));

  let then10 = $derived(thenVals[7]);
  let today10 = $derived(todayVals[7]);
  let then2 = $derived(thenVals[3]);
  let today2 = $derived(todayVals[3]);
  let gapThen = $derived(then10 !== null && then2 !== null ? Math.round((then10 - then2) * 100) : null);
  let gapWord = $derived(gapThen === null ? "not stored" : gapThen < 0 ? "inverted" : gapThen < 50 ? "flat" : "steep");
  let d2 = $derived(then2 !== null && today2 !== null ? Math.round((today2 - then2) * 100) : null);
  let d10 = $derived(then10 !== null && today10 !== null ? Math.round((today10 - then10) * 100) : null);
  function sg(n) {
    if (n === null || n === undefined) return "n/a";
    return (n > 0 ? "+" : n < 0 ? "-" : "") + Math.abs(n);
  }

  let playing = $state(false);
  let timer = null;
  function stop() {
    if (timer) clearInterval(timer);
    timer = null;
    playing = false;
  }
  function play() {
    if (playing) return stop();
    if (idx >= N) setIdx(0);
    playing = true;
    timer = setInterval(() => {
      if (idx >= N) return stop();
      setIdx(idx + 1);
      if (idx >= N) stop();
    }, 60);
  }
  onDestroy(stop);

  let hover = $state(-1);
  function onMove(e) {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * W;
    const i = Math.round((x - L) / ((W - L - R) / 9));
    hover = Math.max(0, Math.min(9, i));
  }
</script>

{#if !dates.length}
  <p class="eng-note">Opens when dated curves are stored.</p>
{:else}
  <div class="presets" role="group" aria-label="Jump to a week">
    <button type="button" class="pill" onclick={play}>{playing ? "Pause" : "Play ten years"}</button>
    {#each jumps as j (j[0])}
      <button type="button" class="pill" onclick={() => { stop(); setIdx(j[1]); }}>{j[0]}</button>
    {/each}
  </div>
  <div class="chart-wrap">
    <svg viewBox="0 0 {W} {H}" class="curve-svg" aria-hidden="true"
         onpointermove={onMove} onpointerleave={() => (hover = -1)}>
      {#each ticks as t (t)}
        <path class="g" d="M{L} {sy(t).toFixed(1)}H{W - R}" />
        <text x="0" y={(sy(t) + 4).toFixed(1)}>{fmt(t, 1)}%</text>
      {/each}
      {#each LABELS as lab, i (lab)}
        <text x={sx(i).toFixed(1)} y={H - 10} text-anchor="middle">{lab}</text>
      {/each}
      <path d={pathToday} class="today-line" />
      <path d={pathThen} class="then-line" />
      {#each todayVals as v, i (i)}
        {#if v !== null}<circle cx={sx(i).toFixed(1)} cy={sy(v).toFixed(1)} r="4.5" class="today-dot" />{/if}
      {/each}
      {#each thenVals as v, i (i)}
        {#if v !== null}<circle cx={sx(i).toFixed(1)} cy={sy(v).toFixed(1)} r="4.5" class="then-dot" />{/if}
      {/each}
      {#if today10 !== null}<text x={sx(9) + 12} y={sy(today10) + 4} class="lbl blue">Today</text>{/if}
      {#if then10 !== null}<text x={sx(9) + 12} y={sy(then10) + 4} class="lbl">{fmtDate(dates[idx]).split(" ")[0]} {fmtDate(dates[idx]).split(" ")[1]}</text>{/if}
      {#if hover >= 0}
        <line x1={sx(hover)} x2={sx(hover)} y1={T} y2={H - B} class="cross" />
      {/if}
    </svg>
  </div>
  <p class="readout" aria-live="polite">
    {#if hover >= 0}
      {LABELS[hover]}: today {fmt(todayVals[hover], 2)}%, chosen {fmt(thenVals[hover], 2)}%.
    {:else}
      Move across the chart, or use the slider, to read a point.
    {/if}
  </p>
  <div class="sl">
    <label for="cdate">Drag through ten years</label>
    <output id="cout">{fmtDate(dates[idx])}</output>
    <input type="range" id="cdate" min="0" max={N} step="1" value={idx}
           oninput={(e) => { stop(); setIdx(Number(e.target.value)); }} />
  </div>
  <p class="say">
    Then, the 10-year was {fmt(then10, 2)}% and the curve was {gapWord}
    {#if gapThen !== null}({sg(gapThen)} bp){/if}. Since then the 2-year has moved {sg(d2)} bp and the 10-year {sg(d10)} bp.
    The blue line is today; the dark line is the date you chose.
  </p>
  <details class="eng-table">
    <summary>Show the curve as a table</summary>
    <table class="data">
      <thead><tr><th scope="col">Length</th><th scope="col" class="num">Today</th><th scope="col" class="num">{fmtDate(dates[idx])}</th></tr></thead>
      <tbody>
        {#each LABELS as lab, i (lab)}
          <tr><th scope="row">{lab}</th><td class="num">{fmt(todayVals[i], 2)}%</td><td class="num">{fmt(thenVals[i], 2)}%</td></tr>
        {/each}
      </tbody>
    </table>
  </details>
{/if}

<style>
  .presets { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 12px; }
  .pill {
    border: 1px solid var(--line); background: var(--panel); color: var(--ink); border-radius: 20px;
    padding: 7px 12px; font-size: 14px; cursor: pointer; min-height: 36px;
  }
  .pill:hover { border-color: var(--blue); }
  .chart-wrap { width: 100%; }
  .curve-svg { display: block; width: 100%; height: auto; overflow: visible; }
  .curve-svg text { font-size: 13px; fill: var(--soft); }
  .curve-svg .g { stroke: var(--line); stroke-width: 1; }
  .curve-svg .today-line, .curve-svg .then-line { fill: none; stroke-width: 3; }
  .curve-svg .today-line { stroke: var(--blue); }
  .curve-svg .then-line { stroke: var(--ink); }
  .curve-svg .today-dot { fill: var(--blue); }
  .curve-svg .then-dot { fill: var(--ink); }
  .curve-svg .lbl { font-weight: 600; fill: var(--ink); }
  .curve-svg .lbl.blue { fill: var(--blue); }
  .curve-svg .cross { stroke: var(--ink); stroke-dasharray: 3 3; stroke-width: 1; }
  .readout { font-size: 13px; color: var(--ink-2); margin: 6px 0 4px; min-height: 20px; }
  .sl { display: grid; grid-template-columns: 1fr auto; gap: 4px 10px; align-items: baseline; margin-top: 8px; }
  .sl label { font-size: 15px; font-weight: 500; }
  .sl output { font-size: 14px; font-variant-numeric: tabular-nums; color: var(--ink-2); }
  .sl input { grid-column: 1 / -1; width: 100%; accent-color: var(--blue); min-height: 24px; }
  .say { margin: 10px 0 6px; max-width: 78ch; }
  .eng-table { margin-top: 10px; font-size: 14px; }
  .eng-table summary { cursor: pointer; color: var(--blue); }
  .eng-table table { margin-top: 8px; max-width: 520px; }
  .eng-note { font-size: 13px; color: var(--soft); }
</style>
