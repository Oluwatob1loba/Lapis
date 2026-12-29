<script>
  import { fmt } from "../../lib/format.js";
  import TimeChart from "../TimeChart.svelte";
  let { cross, compare_tabs = [] } = $props();
  let rows = $derived(cross?.rows || []);
  let tab = $state(0);
  let showCompare = $state(false);
  let tabRows = $derived.by(() => {
    const t = compare_tabs[tab];
    if (!t) return [];
    const out = [];
    for (const item of t.items || []) {
      for (const [d, v] of item.rows || []) {
        if (v !== null && v !== undefined) out.push({ date: new Date(d + "T00:00:00"), value: v, series: item.label });
      }
    }
    return out;
  });
  let tabNames = $derived((compare_tabs[tab]?.items || []).map((i) => i.label));
  let linePath = $derived.by(() => {
    const pts = rows.filter((r) => r.now !== null);
    if (pts.length < 2) return "";
    const W = 420, H = 120, L = 30, R = 20, T = 10, B = 22;
    const ys = pts.map((r) => r.now);
    const lo = Math.min(...ys) - 0.1, hi = Math.max(...ys) + 0.1;
    return pts.map((r, i) => {
      const x = L + (i / (pts.length - 1)) * (W - L - R);
      const y = H - B - ((r.now - lo) / (hi - lo || 1)) * (H - T - B);
      return (i ? "L" : "M") + x.toFixed(1) + " " + y.toFixed(1);
    }).join(" ");
  });
</script>

{#if rows.length}
  <section class="obj-block" id="cross-section" aria-label={cross.title}>
    <div class="block-head"><h2>{cross.title}</h2></div>
    <div class={cross.svg === false ? "cross-inner one" : "cross-inner"}>
      {#if cross.svg !== false}
        <svg viewBox="0 0 420 120" class="cross-svg" role="img" aria-label={cross.aria || "Treasury curve now, percent"}>
          <path d={linePath} class="series" />
        </svg>
      {/if}
      <div class="table-wrap">
        <table class="data">
          <thead>
            <tr><th scope="col">{cross.row_head || "Tenor"}</th><th scope="col" class="num">Now</th><th scope="col" class="num">3m ago</th><th scope="col" class="num">12m ago</th></tr>
          </thead>
          <tbody>
            {#each rows as r (r.tenor)}
              <tr><th scope="row">{r.tenor}</th><td class="num">{fmt(r.now, 2)}</td><td class="num">{fmt(r["3m"], 2)}</td><td class="num">{fmt(r["12m"], 2)}</td></tr>
            {/each}
          </tbody>
        </table>
      </div>
    </div>
    {#if compare_tabs.length}
      <button type="button" class="cmp-toggle ctrl" aria-expanded={showCompare}
              onclick={() => (showCompare = !showCompare)}>
        {showCompare ? "Hide comparison" : "Compare parts, forwards and curve"}
      </button>
      {#if showCompare}
        <div class="cmp-head">
          <div class="tabs">
            {#each compare_tabs as t, i (t.label)}
              <button type="button" class={tab === i ? "on" : ""} onclick={() => (tab = i)}>{t.label}</button>
            {/each}
          </div>
        </div>
        {#if tabRows.length}
          <TimeChart rows={tabRows} seriesNames={tabNames} unit="%" digits={2} height={190}
                     note="Two-year window. Ends on the latest published date." />
        {/if}
      {/if}
    {/if}
  </section>
{/if}

<style>
  .cross-inner { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: start; }
  .cross-inner.one { grid-template-columns: 1fr; }
  .cross-svg { width: 100%; height: 120px; }
  .series { fill: none; stroke: var(--ink); stroke-width: 1.6; }
  .cmp-toggle { margin-top: 10px; min-height: 24px; padding: 2px 8px; font-size: 13px; border: 1px solid var(--line); border-radius: 3px; background: var(--bg); color: var(--ink); cursor: pointer; }
  .cmp-head { display: flex; gap: 12px; align-items: baseline; flex-wrap: wrap; margin-top: 8px; }
  .tabs { display: flex; gap: 4px; flex-wrap: wrap; }
  .tabs button { min-height: 24px; background: none; border: 1px solid var(--line); border-radius: 20px; padding: 2px 10px; font-size: 13px; color: var(--ink2); cursor: pointer; }
  .tabs button.on { background: var(--ink); color: var(--card); border-color: var(--ink); }
  @media (max-width: 700px) { .cross-inner { grid-template-columns: 1fr; } }
</style>
