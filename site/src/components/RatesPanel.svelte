<script>
  import * as Plot from "@observablehq/plot";
  import LineChart from "./LineChart.svelte";
  import { fmt, signed, fmtDate } from "../lib/format.js";

  let { board, seriesMap } = $props();

  const TENORS = [
    ["3m", "US.S6.UST_3M"],
    ["2y", "US.S6.UST_2Y"],
    ["5y", "US.S6.UST_5Y"],
    ["10y", "US.S6.UST_10Y"],
    ["30y", "US.S6.UST_30Y"],
  ];

  let tile = $derived((board.tiles || []).find((t) => t.id === "market_pricing"));
  let ev = $derived(tile ? tile.evidence : {});
  let f = $derived(ev.features || {});
  let regimes = $derived(f.curve_regimes || []);

  let obs = (sid) => (seriesMap[sid] || {}).observations || [];
  let last = (sid) => {
    const o = obs(sid);
    return o.length ? o[o.length - 1][1] : null;
  };
  let back = (sid, n) => {
    const o = obs(sid);
    return o.length > n ? o[o.length - 1 - n][1] : null;
  };

  let curveRows = $derived.by(() => {
    const out = [];
    for (const [name, sid] of TENORS) {
      const now = last(sid);
      const then = back(sid, 63);
      if (now !== null) out.push({ tenor: name, value: now, series: "Now" });
      if (then !== null) out.push({ tenor: name, value: then, series: "63 trading days ago" });
    }
    return out;
  });

  let curveEl = $state();
  $effect(() => {
    if (!curveEl) return;
    if (!curveRows.length) {
      curveEl.replaceChildren();
      return;
    }
    const chart = Plot.plot({
      width: 520,
      height: 240,
      marginLeft: 46,
      marginRight: 14,
      marginTop: 8,
      marginBottom: 34,
      style: { fontSize: "11px", background: "transparent", color: "#6a7280" },
      x: { label: null, domain: TENORS.map((t) => t[0]), tickSize: 0 },
      y: { label: null, grid: true, tickFormat: (d) => d + "%" },
      color: { domain: ["Now", "63 trading days ago"], range: ["#1b1e23", "#9aa1ab"], legend: true },
      marks: [
        Plot.line(curveRows, { x: "tenor", y: "value", stroke: "series", strokeWidth: 1.8 }),
        Plot.dot(curveRows, { x: "tenor", y: "value", fill: "series", r: 3.2 }),
      ],
    });
    curveEl.replaceChildren(chart);
    return () => chart.remove();
  });

  let realChg = $derived(
    last("US.S6.UST_10Y_REAL") !== null && back("US.S6.UST_10Y_REAL", 63) !== null
      ? (last("US.S6.UST_10Y_REAL") - back("US.S6.UST_10Y_REAL", 63)) * 100
      : null
  );
  let beChg = $derived(
    last("US.S6.BREAKEVEN_10Y") !== null && back("US.S6.BREAKEVEN_10Y", 63) !== null
      ? (last("US.S6.BREAKEVEN_10Y") - back("US.S6.BREAKEVEN_10Y", 63)) * 100
      : null
  );

  let rbRows = $derived.by(() => {
    const real = obs("US.S6.UST_10Y_REAL");
    const be = obs("US.S6.BREAKEVEN_10Y");
    if (!real.length) return [];
    const [y, m, d] = real[real.length - 1][0].split("-").map(Number);
    const cut = `${y - 5}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
    const out = [];
    for (const [dd, v] of real) if (dd >= cut) out.push({ date: new Date(dd + "T00:00:00"), value: v, series: "10y real yield" });
    for (const [dd, v] of be) if (dd >= cut) out.push({ date: new Date(dd + "T00:00:00"), value: v, series: "10y breakeven" });
    return out;
  });

  let beSeries = $derived((seriesMap["US.S6.BREAKEVEN_10Y"] || {}).observations || []);
  let lastDate = $derived(beSeries.length ? beSeries[beSeries.length - 1][0] : null);
</script>

<h2 class="sec">Rates and the curve</h2>
<p class="lede">
  The market pricing tile reads the 10y nominal yield over 63 trading days and splits the move into real yield and
  breakeven. The curve panel labels all ten pairs on two axes: direction (mean change of the two legs) and spread
  (long leg minus short leg). Both cutoffs are 10 basis points.
</p>

<div class="stats">
  <div class="stat">
    <div class="k">10y nominal</div>
    <div class="v">{fmt(last("US.S6.UST_10Y"), 2)}%</div>
    <div class="s">{signed(f.chg63_bp, 1)} bp over 63 days</div>
  </div>
  <div class="stat">
    <div class="k">10y real yield</div>
    <div class="v">{fmt(last("US.S6.UST_10Y_REAL"), 2)}%</div>
    <div class="s">{signed(realChg, 1)} bp over 63 days</div>
  </div>
  <div class="stat">
    <div class="k">10y breakeven</div>
    <div class="v">{fmt(last("US.S6.BREAKEVEN_10Y"), 2)}%</div>
    <div class="s">{signed(beChg, 1)} bp over 63 days</div>
  </div>
  <div class="stat">
    <div class="k">Driver of the move</div>
    <div class="v" style="font-size:18px">{tile ? (tile.sublabel || "no driver") : "n/a"}</div>
    <div class="s">{tile ? tile.label : ""}{realChg !== null && beChg !== null ? "; " + (Math.abs(realChg) >= Math.abs(beChg) ? "real yield moved more" : "breakeven moved more") : ""}</div>
  </div>
  <div class="stat">
    <div class="k">Real 10y percentile</div>
    <div class="v">{fmt(f.real_10y_percentile, 1)}</div>
    <div class="s">10-year window</div>
  </div>
</div>

<div class="two">
  <div class="panel">
    <h4>Treasury curve</h4>
    <div class="cap">Constant-maturity yields now and 63 trading days ago, {lastDate ? fmtDate(lastDate) : ""}.</div>
    <div class="chart" bind:this={curveEl}></div>
  </div>
  <div class="panel">
    <h4>Real yield and breakeven, percent</h4>
    <div class="cap">The 10y nominal is the sum of the real yield and breakeven inflation. Last five years.</div>
    <LineChart
      rows={rbRows}
      seriesNames={["10y real yield", "10y breakeven"]}
      colors={["#2f5d8a", "#9c5636"]}
      unit="%"
      height={240}
      width={520}
    />
  </div>
</div>

<h3 class="sub">Ten curve pairs, 63 trading days</h3>
<div class="table-wrap" style="max-height:none">
  <table class="data">
    <thead>
      <tr>
        <th>Pair</th>
        <th>Label</th>
        <th class="r">Spread change, bp</th>
        <th class="r">Mean leg change, bp</th>
        <th>Short leg</th>
        <th>Long leg</th>
      </tr>
    </thead>
    <tbody>
      {#each regimes as r}
        <tr>
          <td>{r.pair}</td>
          <td>{r.label}</td>
          <td class="r">{r.spread_chg_bp === null ? "n/a" : signed(r.spread_chg_bp, 1)}</td>
          <td class="r">{r.mean_leg_chg_bp === null ? "n/a" : signed(r.mean_leg_chg_bp, 1)}</td>
          <td>{r.short || "n/a"}</td>
          <td>{r.long || "n/a"}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<h3 class="sub">Long end and policy context</h3>
<div class="two">
  <div class="panel">
    <h4>Priced path and slope</h4>
    <div class="kvline"><span class="k">2y minus EFFR</span><span class="v">{f.priced_path_2y_minus_effr_bp !== undefined ? signed(f.priced_path_2y_minus_effr_bp, 1) + " bp" : "n/a"}</span></div>
    <div class="kvline"><span class="k">10y minus EFFR</span><span class="v">{f.slope_10y_minus_effr_bp !== undefined ? signed(f.slope_10y_minus_effr_bp, 1) + " bp" : "n/a"}</span></div>
    <div class="kvline"><span class="k">Term premium change</span><span class="v">{f.term_premium_chg63_bp !== undefined ? signed(f.term_premium_chg63_bp, 1) + " bp" : "missing (ACM adapter pending)"}</span></div>
    <p class="small" style="margin-top:8px">
      A 2y yield above EFFR means the market prices policy higher over the next two years. A long end that moves without
      the policy path is either the expected path or the term premium; the ACM term premium is not loaded yet, so the
      split is not shown.
    </p>
  </div>
  <div class="panel">
    <h4>What the curve labels mean</h4>
    <p class="small" style="margin-top:6px">
      Direction axis: the average change of the two legs. At or above +10 bp is bear (yields up), at or below -10 bp is
      bull (yields down), otherwise unchanged. Spread axis: the long leg minus the short leg. At or above +10 bp is a
      steepener, at or below -10 bp is a flattener, otherwise flat. The label is descriptive, not a forecast.
    </p>
    <p class="small">
      Examples from the table: "3m10s bear flattener" means both yields rose on average, and the 3m rose more than the
      10y, so the spread narrowed.
    </p>
  </div>
</div>
