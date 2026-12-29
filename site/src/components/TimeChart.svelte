<script>
  import * as Plot from "@observablehq/plot";

  // Time series chart with a Svelte hover layer over the Observable Plot SVG.
  // rows: [{date: Date, value: number, series: string}]
  // shared: ms timestamp of a hover date broadcast by another chart on the page (crosshair only).
  // onhover: called with the ms timestamp under the pointer, or null on leave.
  let {
    rows = [],
    seriesNames = [],
    colors = ["#1b1e23", "#2f5d8a", "#9c5636", "#6b7280"],
    unit = "",
    height = 210,
    digits = 2,
    note = "",
    highlight = null,
    onpick = null,
    shared = null,
    onhover = null,
  } = $props();

  const M = { l: 44, r: 12, t: 6, b: 26 };
  const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  let cw = $state(520);
  let el = $state();
  let local = $state(null);

  let width = $derived(Math.max(260, cw || 520));
  let plotW = $derived(width - M.l - M.r);
  let plotH = $derived(height - M.t - M.b);

  let dates = $derived.by(() => {
    const s = new Set();
    for (const r of rows) s.add(+r.date);
    return [...s].sort((a, b) => a - b);
  });
  let byDate = $derived.by(() => {
    const m = new Map();
    for (const r of rows) {
      const k = +r.date;
      if (!m.has(k)) m.set(k, {});
      m.get(k)[r.series] = r.value;
    }
    return m;
  });

  $effect(() => {
    if (!el) return;
    if (!rows.length) {
      el.replaceChildren();
      return;
    }
    const chart = Plot.plot({
      width,
      height,
      marginLeft: M.l,
      marginRight: M.r,
      marginTop: M.t,
      marginBottom: M.b,
      style: { fontSize: "13px", background: "transparent", color: "#6a7280" },
      x: { label: null, ticks: 5 },
      y: { label: null, grid: true, tickFormat: (d) => `${d}${unit}` },
      color: { domain: seriesNames, range: colors },
      marks: [
        Plot.line(rows, {
          x: "date",
          y: "value",
          stroke: "series",
          strokeWidth: 1.5,
          strokeOpacity: (d) => (highlight && d.series !== highlight ? 0.14 : 1),
        }),
        Plot.dot(rows, {
          x: "date",
          y: "value",
          fill: "series",
          r: 2.2,
          fillOpacity: (d) => (highlight && d.series !== highlight ? 0.08 : 0),
        }),
      ],
    });
    el.replaceChildren(chart);
    return () => chart.remove();
  });

  function at(ms) {
    if (!dates.length) return null;
    let lo = 0;
    let hi = dates.length - 1;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (dates[mid] < ms) lo = mid + 1;
      else hi = mid;
    }
    let idx = lo;
    if (idx > 0 && Math.abs(dates[idx - 1] - ms) < Math.abs(dates[idx] - ms)) idx = lo - 1;
    const k = dates[idx];
    const vals = byDate.get(k) || {};
    const items = seriesNames.map((n, i) => ({
      name: n,
      value: vals[n] === undefined ? null : vals[n],
      color: colors[i % colors.length],
    }));
    const span = Math.max(1, dates[dates.length - 1] - dates[0]);
    return { k, px: ((k - dates[0]) / span) * plotW, items };
  }

  let ghost = $derived(shared === null || shared === undefined ? null : at(shared));
  let hover = $derived(local ?? ghost);

  function move(e) {
    if (!dates.length) return;
    const r = e.currentTarget.getBoundingClientRect();
    const x = e.clientX - r.left;
    const t = Math.max(0, Math.min(1, x / plotW));
    const target = dates[0] + t * (dates[dates.length - 1] - dates[0]);
    local = at(target);
    if (onhover) onhover(local.k);
  }

  function leave() {
    local = null;
    if (onhover) onhover(null);
  }

  function pick() {
    if (local && onpick) onpick(local.items[0].name, new Date(local.k));
  }

  const fmtNum = (v) => (v === null || v === undefined ? "n/a" : Number(v).toFixed(digits));
  const fmtDay = (ms) => {
    const d = new Date(ms);
    return `${d.getDate()} ${MON[d.getMonth()]} ${d.getFullYear()}`;
  };
  let tipLeft = $derived(local ? Math.max(6, Math.min(width - 196, M.l + local.px + 12)) : 0);
</script>

{#if seriesNames.length > 1}
  <div class="legend">
    {#each seriesNames as n, i}
      <span class:dim={highlight && n !== highlight}><i style="background:{colors[i % colors.length]}"></i>{n}</span>
    {/each}
  </div>
{/if}
<div class="tchart" bind:clientWidth={cw}>
  <div bind:this={el}></div>
  {#if rows.length}
    <div
      class="hoverlayer"
      style="left:{M.l}px; top:{M.t}px; width:{plotW}px; height:{plotH}px"
      onpointermove={move}
      onpointerleave={leave}
      onclick={pick}
      role="presentation"
    >
      {#if hover}
        <div class="cross" class:ghost={!local} style="left:{hover.px}px"></div>
      {/if}
    </div>
  {/if}
  {#if local}
    <div class="chart-tip" style="left:{tipLeft}px; top:{M.t}px">
      <div class="ct-date">{fmtDay(local.k)}</div>
      {#each local.items as it}
        <div class="ct-row">
          <span class="sw" style="background:{it.color}"></span>
          <span class="ct-name">{it.name}</span>
          <span class="ct-val">{fmtNum(it.value)}{unit}</span>
        </div>
      {/each}
      {#if note}<div class="ct-note">{note}</div>{/if}
    </div>
  {/if}
</div>
