<script>
  import * as Plot from "@observablehq/plot";

  // Curve chart with a Svelte hover layer over the Observable Plot SVG.
  // tenors: [[key, label]]; rows: [{tenor: key, value, series}]
  // hot: tenor key lit from outside (hovering a leg chip); onhover: emits the tenor key under the pointer.
  let {
    tenors = [],
    rows = [],
    selected = null,
    hot = null,
    onpick = null,
    onhover = null,
    height = 250,
  } = $props();

  const M = { l: 44, r: 12, t: 6, b: 28 };
  const SERIES = ["Now", "3 months ago", "12 months ago"];
  const COLORS = ["#1b1e23", "#6b7280", "#b9b3a6"];

  let cw = $state(520);
  let el = $state();
  let local = $state(null);

  let width = $derived(Math.max(280, cw || 520));
  let plotW = $derived(width - M.l - M.r);
  let plotH = $derived(height - M.t - M.b);
  let keys = $derived(tenors.map((t) => t[0]));
  let labels = $derived(Object.fromEntries(tenors));
  let idx = $derived(Object.fromEntries(keys.map((k, i) => [k, i])));
  let pRows = $derived(
    rows.filter((r) => r.tenor in idx).map((r) => ({ i: idx[r.tenor], value: r.value, series: r.series, tenor: r.tenor }))
  );

  let byTenor = $derived.by(() => {
    const m = {};
    for (const r of rows) {
      if (!m[r.tenor]) m[r.tenor] = {};
      m[r.tenor][r.series] = r.value;
    }
    return m;
  });

  function at(tenor) {
    if (!keys.length || !(tenor in idx)) return null;
    const i = idx[tenor];
    const vals = byTenor[tenor] || {};
    const items = SERIES.map((s, k) => ({
      name: s,
      value: vals[s] === undefined ? null : vals[s],
      color: COLORS[k],
    }));
    return { tenor, px: (i / Math.max(1, keys.length - 1)) * plotW, items };
  }

  let active = $derived(local ?? (hot ? at(hot) : null));
  let activeTenor = $derived(active ? active.tenor : null);

  $effect(() => {
    if (!el) return;
    if (!pRows.length) {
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
      style: { fontSize: "11px", background: "transparent", color: "#6a7280" },
      x: {
        label: null,
        domain: [0, Math.max(1, keys.length - 1)],
        ticks: keys.map((_, i) => i),
        tickFormat: (i) => labels[keys[i]] ?? "",
        tickSize: 0,
      },
      y: { label: null, grid: true, tickFormat: (d) => d + "%" },
      color: { domain: SERIES, range: COLORS },
      marks: [
        Plot.line(pRows, { x: "i", y: "value", stroke: "series", strokeWidth: 1.6 }),
        Plot.dot(pRows, {
          x: "i",
          y: "value",
          fill: "series",
          r: (d) => (d.series === "Now" && (d.tenor === selected || d.tenor === activeTenor) ? 5.5 : 3),
        }),
      ],
    });
    el.replaceChildren(chart);
    return () => chart.remove();
  });

  function move(e) {
    if (!keys.length) return;
    const r = e.currentTarget.getBoundingClientRect();
    const x = e.clientX - r.left;
    const i = Math.max(0, Math.min(keys.length - 1, Math.round((x / plotW) * (keys.length - 1))));
    const tenor = keys[i];
    local = at(tenor);
    if (onhover) onhover(tenor);
  }

  function leave() {
    local = null;
    if (onhover) onhover(null);
  }

  function pick() {
    if (local && onpick) onpick(local.tenor);
  }

  const fmtNum = (v) => (v === null || v === undefined ? "n/a" : Number(v).toFixed(2));
  let tipLeft = $derived(local ? Math.max(6, Math.min(width - 196, M.l + local.px + 12)) : 0);
  let chg12 = $derived.by(() => {
    if (!local) return null;
    const it = local.items;
    if (it[0].value === null || it[2].value === null) return null;
    return Math.round((it[0].value - it[2].value) * 1000) / 10;
  });
</script>

<div class="legend">
  {#each SERIES as s, k}
    <span><i style="background:{COLORS[k]}"></i>{s}</span>
  {/each}
</div>
<div class="tchart" bind:clientWidth={cw}>
  <div bind:this={el}></div>
  {#if pRows.length}
    <div
      class="hoverlayer"
      style="left:{M.l}px; top:{M.t}px; width:{plotW}px; height:{plotH}px"
      onpointermove={move}
      onpointerleave={leave}
      onclick={pick}
      role="presentation"
    >
      {#if active}
        <div class="cross" class:ghost={!local} style="left:{active.px}px"></div>
      {/if}
    </div>
  {/if}
  {#if local}
    <div class="chart-tip" style="left:{tipLeft}px; top:{M.t}px">
      <div class="ct-date">{labels[local.tenor] || local.tenor} &middot; click to open leg</div>
      {#each local.items as it}
        <div class="ct-row">
          <span class="sw" style="background:{it.color}"></span>
          <span class="ct-name">{it.name}</span>
          <span class="ct-val">{fmtNum(it.value)}%</span>
        </div>
      {/each}
      {#if chg12 !== null}
        <div class="ct-note">Change over 12 months: {chg12 > 0 ? "+" : ""}{chg12} bp</div>
      {/if}
    </div>
  {/if}
</div>
