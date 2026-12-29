<script>
  // Rates what-if lab: sliders on the parts of the 10-year identity. Arithmetic only, no theory link.
  import { fmt } from "../../lib/format.js";

  let { obj } = $props();
  let v = $derived(obj.values || {});
  let cs = $derived(obj.cross_section || {});
  function num(x) {
    const n = Number(x);
    return x === null || x === undefined || Number.isNaN(n) ? null : n;
  }
  let y0 = $derived(num(v.y10));
  let real0 = $derived(num(v.real));
  let be0 = $derived(num(v.be));
  let tp0 = $derived(num(v.tp));
  let path0 = $derived(num(v.rn));
  let y20 = $derived.by(() => {
    const r = (cs.rows || []).find((x) => String(x.tenor).toLowerCase() === "2y");
    return r ? num(r.now) : null;
  });
  let ready = $derived([y0, real0, be0, tp0, path0, y20].every((x) => x !== null));

  let d = $state({ y2: 0, path: 0, tp: 0, be: 0 });
  let presetOn = $state(-1);

  const SLIDERS = [
    { key: "y2", label: "2-year yield", hint: "Mostly the Fed over two years" },
    { key: "path", label: "Expected Fed path, ten years", hint: "The average of the long chain" },
    { key: "tp", label: "Term premium", hint: "Extra pay for locking money up" },
    { key: "be", label: "Inflation part", hint: "How much of the 10-year is inflation" },
  ];
  const PRESETS = [
    ["Fed holds higher for longer", { y2: 50, path: 30, tp: 0, be: -5 }],
    ["Investors want more to lend long", { y2: 0, path: 0, tp: 50, be: 5 }],
    ["Inflation scare", { y2: 30, path: 35, tp: 15, be: 40 }],
    ["Rush to safety", { y2: -60, path: -35, tp: -25, be: -20 }],
    ["Reset", { y2: 0, path: 0, tp: 0, be: 0 }],
  ];
  const WHY = {
    "Bear steepener": "Rates rose and long ones rose more. The usual reading is more inflation worry or a higher term premium.",
    "Bear flattener": "Rates rose and short ones rose more. The usual reading is a tougher Fed.",
    "Bull steepener": "Rates fell and short ones fell more. The usual reading is Fed cuts ahead.",
    "Bull flattener": "Rates fell and long ones fell more. The usual reading is a rush to safety or less inflation worry.",
    "Parallel shift": "Short and long rates moved by the same amount.",
    "No change": "Pick a story above or drag a slider.",
  };

  function sg(n, dec = 0) {
    if (n === null || n === undefined) return "n/a";
    const s = Math.abs(Number(n)).toFixed(dec);
    return (n > 0 ? "+" : n < 0 ? "-" : "") + s;
  }
  function applyPreset(i) {
    d = { ...PRESETS[i][1] };
    presetOn = i < 4 ? i : -1;
  }

  let dy = $derived((d.path + d.tp) / 100);
  let y = $derived(ready ? y0 + dy : null);
  let be = $derived(ready ? be0 + d.be / 100 : null);
  let real = $derived(ready ? y - be : null);
  let two = $derived(ready ? y20 + d.y2 / 100 : null);
  let gap = $derived(ready ? (y - two) * 100 : null);
  let gap0 = $derived(ready ? (y0 - y20) * 100 : null);
  let dg = $derived(ready ? Math.round(gap - gap0) : 0);
  let avg = $derived((d.y2 + dy * 100) / 2);
  let shiftName = $derived.by(() => {
    if (!dg) return avg ? "Parallel shift" : "No change";
    const prefix = Math.abs(avg) < 1e-9 ? "Twist, " : avg > 0 ? "Bear " : "Bull ";
    return prefix + (dg > 0 ? "steepener" : "flattener");
  });
  let why = $derived(WHY[shiftName] || "Short and long rates moved in opposite directions.");
  let gapWord = $derived(gap === null ? "" : gap < 0 ? "inverted" : gap < 50 ? "flat" : "steep");

  function price(c, yy) {
    let p = 0;
    for (let i = 1; i <= 20; i++) p += c / 2 / Math.pow(1 + yy / 200, i);
    return p + 100 / Math.pow(1 + yy / 200, 20);
  }
  let pr = $derived(ready ? price(y0, y) - 100 : null);
  let pv100 = $derived(ready ? 100 / Math.pow(1 + y / 200, 20) : null);
  let pv100Today = $derived(ready ? 100 / Math.pow(1 + y0 / 200, 20) : null);
  let barWidth = (p, t) => Math.min(100, Math.max(20, (p + t) * (100 / 8)));
  let todayPath = $derived(ready ? y0 - tp0 : 0);
  let whatPath = $derived(ready ? todayPath + d.path / 100 : 0);
  let roundingNote = $derived(ready && Math.abs(y0 - (path0 + tp0)) > 0.005
    ? `Model rounding: the expected path ${fmt(path0, 2)} plus term premium ${fmt(tp0, 2)} gives ${fmt(path0 + tp0, 2)}, against a 10-year of ${fmt(y0, 2)}.`
    : "");
</script>

{#if !ready}
  <p class="eng-note">Opens when the 10-year and its parts are stored.</p>
{:else}
  <div class="presets" role="group" aria-label="Presets">
    {#each PRESETS as p, i (p[0])}
      <button type="button" class="pill" aria-pressed={presetOn === i} onclick={() => applyPreset(i)}>{p[0]}</button>
    {/each}
  </div>
  <div class="lab-grid">
    <div>
      <h3>Today</h3>
      <div class="bar" style="width:{barWidth(todayPath, tp0)}%">
        <div style="flex:{Math.max(todayPath, 0.01)}"><b>{fmt(todayPath, 2)}</b> Expected path</div>
        <div style="flex:{Math.max(tp0, 0.9)}"><b>{fmt(tp0, 2)}</b> <span>Premium</span></div>
      </div>
      <div class="bar" style="width:{barWidth(real0, be0)}%">
        <div style="flex:{Math.max(real0, 0.01)}"><b>{fmt(real0, 2)}</b> Real part</div>
        <div style="flex:{Math.max(be0, 0.01)}"><b>{fmt(be0, 2)}</b> Inflation part</div>
      </div>
      <h3>Your what-if</h3>
      <div class="bar" style="width:{barWidth(whatPath, tp0 + d.tp / 100)}%">
        <div style="flex:{Math.max(whatPath, 0.01)}"><b>{fmt(whatPath, 2)}</b> Expected path</div>
        <div style="flex:{Math.max(tp0 + d.tp / 100, 0.9)}"><b>{fmt(tp0 + d.tp / 100, 2)}</b> <span>Premium</span></div>
      </div>
      <div class="bar" style="width:{barWidth(real, be)}%">
        <div style="flex:{Math.max(real, 0.01)}"><b>{fmt(real, 2)}</b> Real part</div>
        <div style="flex:{Math.max(be, 0.01)}"><b>{fmt(be, 2)}</b> Inflation part</div>
      </div>
      <p class="lab-say"><b>{shiftName}</b> {why}</p>
      <div class="lab-figs">
        <div><b>{fmt(y, 2)}%</b><span>10-year yield, from {fmt(y0, 2)}%</span></div>
        <div><b>{sg(gap, 0)} bp</b><span>curve gap, {gapWord}, from {sg(gap0, 0)} bp</span></div>
        <div><b>{sg(pr, 1)}%</b><span>price of a bond bought today</span></div>
        <div><b>${fmt(pv100, 1)}</b><span>today's worth of $100 in ten years, from ${fmt(pv100Today, 1)}</span></div>
      </div>
      {#if roundingNote}<p class="eng-note">{roundingNote}</p>{/if}
    </div>
    <div class="sliders">
      {#each SLIDERS as s (s.key)}
        <div class="sl">
          <label for={"s-" + s.key}><span>{s.label}</span></label>
          <output id={"o-" + s.key}>{sg(d[s.key])} bp</output>
          <input type="range" id={"s-" + s.key} min="-150" max="150" step="5"
                 bind:value={d[s.key]} oninput={() => (presetOn = -1)} />
          <small>{s.hint}</small>
        </div>
      {/each}
    </div>
  </div>
  <p class="eng-note">This is a suppose on today's figures. Arithmetic only; no theory link enters a slider. It is not a forecast.</p>
{/if}

<style>
  .presets { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 14px; }
  .pill {
    border: 1px solid var(--line); background: var(--panel); color: var(--ink); border-radius: 20px;
    padding: 7px 12px; font-size: 14px; cursor: pointer; min-height: 36px;
  }
  .pill:hover { border-color: var(--blue); }
  .pill[aria-pressed="true"] { background: var(--navy); color: #fff; border-color: var(--navy); }
  .lab-grid { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr); gap: 26px; align-items: start; }
  h3 { font-size: 15px; font-weight: 600; margin: 4px 0 6px; color: var(--ink-2); }
  .bar { display: flex; height: 42px; border-radius: 4px; overflow: hidden; margin: 0 0 8px; color: #fff; font-size: 13px; min-width: 220px; }
  .bar > div { background: var(--navy); padding: 6px 10px; display: flex; align-items: baseline; gap: 6px; overflow: hidden; white-space: nowrap; }
  .bar > div + div { background: var(--map-ground); border-left: 2px solid #fff; }
  .bar b { font-size: 15px; font-variant-numeric: tabular-nums; }
  .lab-say { margin: 4px 0 16px; max-width: 66ch; }
  .lab-say b { font-weight: 600; }
  .lab-figs { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-bottom: 8px; }
  .lab-figs > div { border-top: 1px solid var(--line); padding-top: 7px; }
  .lab-figs b { display: block; font-size: 22px; font-weight: 600; font-variant-numeric: tabular-nums; }
  .lab-figs span { font-size: 13px; color: var(--soft); }
  .sliders { display: grid; gap: 16px; }
  .sl { display: grid; grid-template-columns: 1fr auto; gap: 4px 10px; align-items: baseline; }
  .sl label { font-size: 15px; font-weight: 500; }
  .sl output { font-size: 14px; font-variant-numeric: tabular-nums; color: var(--ink-2); }
  .sl input { grid-column: 1 / -1; width: 100%; accent-color: var(--blue); min-height: 24px; }
  .sl small { grid-column: 1 / -1; font-size: 13px; color: var(--soft); }
  .eng-note { font-size: 13px; color: var(--soft); margin: 10px 0 0; }
  @media (max-width: 860px) { .lab-grid { grid-template-columns: 1fr; } }
  @media (max-width: 520px) { .lab-figs { grid-template-columns: 1fr; } .bar { min-width: 0; } }
</style>
