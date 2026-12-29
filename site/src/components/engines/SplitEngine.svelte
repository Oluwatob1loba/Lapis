<script>
  // Rates split engine: the 10-year as two parts that add, compared between two stored dates.
  import { fmt, fmtDate } from "../../lib/format.js";

  let { data, obj } = $props();
  const MODES = [
    { name: "Real plus inflation", a: "UST_10Y_REAL", aLabel: "Real part", b: "BREAKEVEN_10Y", bLabel: "Inflation part" },
    { name: "Fed path plus premium", a: "RN_10Y", aLabel: "Expected path", b: "TERM_PREM_10Y", bLabel: "Term premium" },
  ];
  const W = 900, H = 300, L = 52, R = 126, T = 18, B = 38;

  let dates = $derived(data.dates || []);
  let parts = $derived(data.parts || {});
  let N = $derived(Math.max(0, dates.length - 1));
  let mode = $state(0);
  let win = $state(52);
  let sidxOverride = $state(null);
  let sidx = $derived(sidxOverride === null ? Math.max(0, dates.length - 14) : Math.max(0, Math.min(sidxOverride, N)));
  function setSidx(v) { sidxOverride = Math.max(0, Math.min(v, N)); }
  let m = $derived(MODES[mode]);
  let start = $derived(Math.max(0, N - win));

  function val(key, i) {
    const a = parts[key];
    const v = a ? a[i] : null;
    return v === null || v === undefined ? null : Number(v);
  }
  let s10 = $derived((i) => val("UST_10Y", i));
  let sa = $derived((i) => val(m.a, i));
  let sb = $derived((i) => val(m.b, i));

  let ys = $derived.by(() => {
    const out = [];
    for (let i = start; i <= N; i++) {
      for (const f of [s10, sa, sb]) {
        const v = f(i);
        if (v !== null) out.push(v);
      }
    }
    return out;
  });
  let lo = $derived.by(() => {
    if (!ys.length) return 0;
    return Math.floor((Math.min(...ys) - 0.3) * 2) / 2;
  });
  let hi = $derived.by(() => {
    if (!ys.length) return 1;
    return Math.ceil((Math.max(...ys) + 0.3) * 2) / 2;
  });
  let sx = $derived((i) => L + ((i - start) * (W - L - R)) / Math.max(1, N - start));
  let sy = $derived((v) => H - B - ((v - lo) / (hi - lo || 1)) * (H - T - B));
  let ticks = $derived.by(() => {
    const out = [];
    for (let k = 0; k <= 4; k++) out.push(lo + ((hi - lo) * k) / 4);
    return out;
  });
  function path(fn) {
    let d = "", pen = false;
    for (let i = start; i <= N; i++) {
      const v = fn(i);
      if (v === null) { pen = false; continue; }
      d += (pen ? "L" : "M") + sx(i).toFixed(1) + " " + sy(v).toFixed(1) + " ";
      pen = true;
    }
    return d;
  }
  let p10 = $derived(path(s10));
  let pa = $derived(path(sa));
  let pb = $derived(path(sb));

  let yearTicks = $derived.by(() => {
    const out = [];
    let lastY = "";
    for (let i = start; i <= N; i++) {
      const y = String(dates[i] || "").slice(0, 4);
      if (y && y !== lastY) { out.push([y, i]); lastY = y; }
    }
    const skip = out.length > 8 ? 2 : 1;
    return out.filter((_, i) => i % skip === 0);
  });

  function setWin(n) {
    win = n;
    if (sidx < Math.max(0, N - win)) setSidx(Math.max(0, N - win));
    if (sidx > N) setSidx(N);
  }

  let then10 = $derived(s10(sidx));
  let thenA = $derived(sa(sidx));
  let thenB = $derived(sb(sidx));
  let now10 = $derived(s10(N));
  let nowA = $derived(sa(N));
  let nowB = $derived(sb(N));

  function bp(a, b) {
    if (a === null || b === null) return null;
    return Math.round((a - b) * 100);
  }
  let A = $derived(bp(now10, then10));
  let aBp = $derived(bp(nowA, thenA));
  let bBp = $derived(bp(nowB, thenB));
  let resid = $derived(A !== null && aBp !== null && bBp !== null ? A - (aBp + bBp) : null);
  let big = $derived(aBp === null || bBp === null ? "" : Math.abs(aBp) >= Math.abs(bBp) ? m.aLabel : m.bLabel);
  function sg(n) {
    if (n === null || n === undefined) return "n/a";
    return (n > 0 ? "+" : n < 0 ? "-" : "") + Math.abs(n);
  }

  let hover = $state(-1);
  function ixFromEvent(e) {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * W;
    const i = Math.round(start + ((x - L) * (N - start)) / Math.max(1, W - L - R));
    return Math.max(start, Math.min(N, i));
  }
  let comps = $derived(obj.composition || []);
</script>

{#if !dates.length || now10 === null}
  <p class="eng-note">Opens when the parts of the 10-year are stored.</p>
{:else}
  <div class="presets" role="group" aria-label="Split and window">
    {#each MODES as md, i (md.name)}
      <button type="button" class="pill" aria-pressed={mode === i} onclick={() => (mode = i)}>{md.name}</button>
    {/each}
    <span class="gap"></span>
    {#each [[52, "1 year"], [156, "3 years"], [N, "10 years"]] as [n, lab]}
      <button type="button" class="pill" aria-pressed={win === n} onclick={() => setWin(n)}>{lab}</button>
    {/each}
  </div>
  <div class="chart-wrap">
    <svg viewBox="0 0 {W} {H}" class="split-svg" aria-hidden="true"
         onpointermove={(e) => (hover = ixFromEvent(e))} onpointerleave={() => (hover = -1)}
         onclick={(e) => setSidx(ixFromEvent(e))}>
      {#each ticks as t (t)}
        <path class="g" d="M{L} {sy(t).toFixed(1)}H{W - R}" />
        <text x="0" y={(sy(t) + 4).toFixed(1)}>{fmt(t, 1)}%</text>
      {/each}
      {#each yearTicks as [y, i] (y + i)}
        <text x={sx(i).toFixed(1)} y={H - 10} text-anchor="middle">{y}</text>
      {/each}
      <path d={p10} class="l10" />
      <path d={pa} class="la" />
      <path d={pb} class="lb" />
      <line x1={sx(sidx)} x2={sx(sidx)} y1={T} y2={H - B} class="mark" />
      {#if then10 !== null}<circle cx={sx(sidx)} cy={sy(then10)} r="5" class="f10" />{/if}
      {#if thenA !== null}<circle cx={sx(sidx)} cy={sy(thenA)} r="5" class="fa" />{/if}
      {#if thenB !== null}<circle cx={sx(sidx)} cy={sy(thenB)} r="5" class="fb" />{/if}
      {#if hover >= 0}
        <line x1={sx(hover)} x2={sx(hover)} y1={T} y2={H - B} class="cross" />
      {/if}
    </svg>
    <div class="legend">
      <span><i class="l10"></i>10-year yield</span>
      <span><i class="la"></i>{m.aLabel}</span>
      <span><i class="lb"></i>{m.bLabel}</span>
    </div>
  </div>
  <p class="readout" aria-live="polite">
    {#if hover >= 0}
      {fmtDate(dates[hover])}: 10-year {fmt(s10(hover), 2)} = {fmt(sa(hover), 2)} {m.aLabel.toLowerCase()} + {fmt(sb(hover), 2)} {m.bLabel.toLowerCase()}.
    {:else}
      Move across the chart, or use the slider, to read a date.
    {/if}
  </p>
  <div class="sl">
    <label for="sdate">Compare today with</label>
    <output id="sout">{fmtDate(dates[sidx])}</output>
    <input type="range" id="sdate" min={start} max={N} step="1" value={sidx}
           oninput={(e) => setSidx(Number(e.target.value))} />
  </div>
  <p class="say">
    Since then the 10-year moved <b>{sg(A)} bp</b>: {sg(aBp)} from the {m.aLabel.toLowerCase()} and {sg(bBp)} from the {m.bLabel.toLowerCase()}.
    {#if resid !== null && resid !== 0} Model rounding or error covers {sg(resid)} bp.{/if}
    {#if big}<b>Mostly the {big.toLowerCase()}.</b>{/if}
  </p>
  {#if comps.length}
    <h3>Today's split, as stored</h3>
    <table class="data comp">
      <thead><tr><th scope="col">Split</th><th scope="col">Whole</th><th scope="col">Parts</th><th scope="col">Left over</th></tr></thead>
      <tbody>
        {#each comps as c (c.id)}
          <tr>
            <td>{c.label}</td>
            <td>{c.whole.label} {c.whole.value}</td>
            <td>{#each c.parts as p, i (p.series_id)}{p.label} {p.value}{#if i < c.parts.length - 1} + {/if}{/each}</td>
            <td>{c.residual}</td>
          </tr>
        {/each}
      </tbody>
    </table>
    <p class="eng-note">Parts must add. A left-over above zero is model rounding and is shown, not hidden.</p>
  {/if}
{/if}

<style>
  .presets { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 12px; align-items: center; }
  .presets .gap { width: 10px; }
  .pill {
    border: 1px solid var(--line); background: var(--panel); color: var(--ink); border-radius: 20px;
    padding: 7px 12px; font-size: 14px; cursor: pointer; min-height: 36px;
  }
  .pill:hover { border-color: var(--blue); }
  .pill[aria-pressed="true"] { background: var(--navy); color: #fff; border-color: var(--navy); }
  .chart-wrap { width: 100%; }
  .split-svg { display: block; width: 100%; height: auto; overflow: visible; cursor: crosshair; }
  .split-svg text { font-size: 13px; fill: var(--soft); }
  .split-svg .g { stroke: var(--line); stroke-width: 1; }
  .split-svg .cross { stroke: var(--ink); stroke-dasharray: 3 3; stroke-width: 1; }
  .split-svg path, .split-svg circle { fill: none; }
  .split-svg .l10 { stroke: var(--ink); stroke-width: 2.6; }
  .split-svg .la { stroke: var(--blue); stroke-width: 2.2; }
  .split-svg .lb { stroke: var(--green); stroke-width: 2.2; }
  .split-svg .mark { stroke: var(--ink); stroke-width: 1.6; }
  .split-svg .f10 { fill: var(--ink); }
  .split-svg .fa { fill: var(--blue); }
  .split-svg .fb { fill: var(--green); }
  .legend { display: flex; flex-wrap: wrap; gap: 14px; font-size: 13px; color: var(--ink-2); margin-top: 4px; }
  .legend i { display: inline-block; width: 14px; height: 3px; margin-right: 5px; vertical-align: middle; }
  .legend i.l10 { background: var(--ink); }
  .legend i.la { background: var(--blue); }
  .legend i.lb { background: var(--green); }
  .readout { font-size: 13px; color: var(--ink-2); margin: 6px 0 4px; min-height: 20px; }
  .sl { display: grid; grid-template-columns: 1fr auto; gap: 4px 10px; align-items: baseline; margin-top: 8px; }
  .sl label { font-size: 15px; font-weight: 500; }
  .sl output { font-size: 14px; font-variant-numeric: tabular-nums; color: var(--ink-2); }
  .sl input { grid-column: 1 / -1; width: 100%; accent-color: var(--blue); min-height: 24px; }
  .say { margin: 10px 0 6px; max-width: 78ch; }
  h3 { font-size: 15px; font-weight: 600; margin: 16px 0 6px; }
  .comp { max-width: 760px; }
  .eng-note { font-size: 13px; color: var(--soft); margin: 8px 0 0; }
</style>
