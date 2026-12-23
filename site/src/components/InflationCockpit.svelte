<script>
  import LineChart from "./LineChart.svelte";
  import { fmt, signed } from "../lib/format.js";

  let { board, seriesMap } = $props();

  let tile = $derived((board.tiles || []).find((t) => t.id === "inflation"));
  let ev = $derived(tile ? tile.evidence : {});
  let cpi = $derived((seriesMap["US.S3.CPI_CORE"] || {}).observations || []);
  let pce = $derived((seriesMap["US.S3.PCE_CORE"] || {}).observations || []);
  let be = $derived((seriesMap["US.S6.BREAKEVEN_10Y"] || {}).observations || []);

  function fiveYearCutoff(obs) {
    if (!obs.length) return "0000-00-00";
    const [y, m, d] = obs[obs.length - 1][0].split("-").map(Number);
    return `${y - 5}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
  }

  let cpiRows = $derived.by(() => {
    const cut = fiveYearCutoff(cpi);
    const out = [];
    for (let i = 12; i < cpi.length; i++) {
      const [d, v] = cpi[i];
      if (d < cut) continue;
      const date = new Date(d + "T00:00:00");
      out.push({ date, value: (v / cpi[i - 12][1] - 1) * 100, series: "Year over year" });
      if (i >= 3) out.push({ date, value: ((v / cpi[i - 3][1]) ** 4 - 1) * 100, series: "3-month annualized" });
    }
    return out;
  });

  let beRows = $derived.by(() => {
    const cut = fiveYearCutoff(be);
    return be.filter((r) => r[0] >= cut).map((r) => ({
      date: new Date(r[0] + "T00:00:00"),
      value: r[1],
      series: "10y breakeven",
    }));
  });

  let feat = (sid, key) => {
    for (const i of ev.inputs || []) if (i.series_id === sid && i.feature && key in i.feature) return i.feature[key];
    return undefined;
  };
  let val = (sid) => {
    for (const i of ev.inputs || []) if (i.series_id === sid) return i.value;
    return undefined;
  };
</script>

<h2 class="sec">Inflation cockpit</h2>
<p class="lede">
  Three gauges feed the inflation tile: core CPI, core PCE, and the 10y breakeven. Each core is read on its 3-month
  annualized rate against 2.5 percent (hot) and 2.0 percent (cool). The breakeven is read on its 3-month change and its
  10-year percentile.
</p>

<div class="stats">
  <div class="stat">
    <div class="k">Core CPI, 3m annualized</div>
    <div class="v">{fmt(feat("US.S3.CPI_CORE", "ann3m"), 2)}%</div>
    <div class="s">{feat("US.S3.CPI_CORE", "hot") ? "hot, at or above 2.5" : "not hot"}</div>
  </div>
  <div class="stat">
    <div class="k">Core CPI, year over year</div>
    <div class="v">{fmt(feat("US.S3.CPI_CORE", "yoy"), 2)}%</div>
    <div class="s">index {fmt(val("US.S3.CPI_CORE"), 2)}</div>
  </div>
  <div class="stat">
    <div class="k">10y breakeven</div>
    <div class="v">{fmt(val("US.S6.BREAKEVEN_10Y"), 2)}%</div>
    <div class="s">{signed(feat("US.S6.BREAKEVEN_10Y", "chg3m_pp"), 2)} pp over 3 months</div>
  </div>
  <div class="stat">
    <div class="k">Breakeven percentile</div>
    <div class="v">{fmt(feat("US.S6.BREAKEVEN_10Y", "percentile"), 1)}</div>
    <div class="s">10-year window</div>
  </div>
  <div class="stat">
    <div class="k">Core PCE</div>
    <div class="v">{pce.length ? fmt(pce[pce.length - 1][1], 2) : "missing"}</div>
    <div class="s">{pce.length ? "price index" : "needs BEA API key"}</div>
  </div>
</div>

<div class="two">
  <div class="panel">
    <h4>Core CPI, percent</h4>
    <div class="cap">Year over year and 3-month annualized, last five years. Dashed lines at 2.5 and 2.0.</div>
    <LineChart
      rows={cpiRows}
      seriesNames={["Year over year", "3-month annualized"]}
      colors={["#1b1e23", "#2f5d8a"]}
      thresholds={[2.5, 2.0]}
      unit="%"
      height={240}
      width={520}
    />
  </div>
  <div class="panel">
    <h4>10y breakeven inflation, percent</h4>
    <div class="cap">10y nominal minus 10y real Treasury yield, last five years.</div>
    <LineChart
      rows={beRows}
      seriesNames={["10y breakeven"]}
      colors={["#9c5636"]}
      unit="%"
      height={240}
      width={520}
      legend={false}
    />
  </div>
</div>

{#if !pce.length}
  <div class="missing-box" style="margin-top:14px">
    <b>Core PCE is missing.</b> The adapter reads BEA NIPA table 2.8.5 line 25 and needs a free API key in the
    <code>BEA_API_KEY</code> environment variable. Without it the inflation tile reads 2 of 3 gauges: core CPI and the
    10y breakeven. With 2 present the rule still produces a label; the missing gauge is listed under the tile and in
    the rule panel.
  </div>
{/if}

<h3 class="sub">How the label is read</h3>
<p class="lede">
  {#if tile}
    {tile.label}: {ev.features.hot} hot and {ev.features.cool} cool of 3 gauges, {ev.breadth}. Rising needs at least two
    hot gauges; Easing needs at least two cool gauges; anything else is Sticky.
  {/if}
</p>
