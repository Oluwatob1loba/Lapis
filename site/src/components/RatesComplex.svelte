<script>
  import * as Plot from "@observablehq/plot";
  import LineChart from "./LineChart.svelte";
  import { fmt, signed, fmtDate } from "../lib/format.js";

  let { rates, seriesMap, board, annotate = (s) => s } = $props();

  let read = $derived(rates.read || {});
  let ev = $derived(read.evidence || {});
  let f = $derived(ev.features || {});
  let dims = $derived(f.dimensions || {});
  let flags = $derived(f.flags || []);
  let legs = $derived(rates.legs || []);
  let missingLegs = $derived(rates.missing_legs || []);
  let auctions = $derived(rates.auctions || []);
  let bench = $derived(rates.benchmark || {});
  let rule = $derived(rates.rule || {});
  let parts = $derived([...new Set(legs.map((l) => l.part))]);

  const TENORS = [
    ["3m", "US.S6.UST_3M"], ["6m", "US.S6.UST_6M"], ["1y", "US.S6.UST_1Y"], ["2y", "US.S6.UST_2Y"],
    ["3y", "US.S6.UST_3Y"], ["5y", "US.S6.UST_5Y"], ["7y", "US.S6.UST_7Y"], ["10y", "US.S6.UST_10Y"],
    ["20y", "US.S6.UST_20Y"], ["30y", "US.S6.UST_30Y"],
  ];

  let obs = (sid) => ((seriesMap && seriesMap[sid]) || {}).observations || [];
  let last = (sid) => {
    const o = obs(sid);
    return o.length ? o[o.length - 1] : null;
  };
  let val = (sid) => {
    const l = last(sid);
    return l ? l[1] : null;
  };
  let bpChg = (sid, n) => {
    const o = obs(sid);
    return o.length > n ? (o[o.length - 1][1] - o[o.length - 1 - n][1]) * 100 : null;
  };
  let sinceRows = (ids, names, years = 5) => {
    const out = [];
    ids.forEach((sid, k) => {
      const o = obs(sid);
      if (!o.length) return;
      const [y, m, d] = o[o.length - 1][0].split("-").map(Number);
      const cut = `${y - years}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
      for (const [dd, v] of o) if (dd >= cut) out.push({ date: new Date(dd + "T00:00:00"), value: v, series: names[k] });
    });
    return out;
  };

  // ---- curve chart: now, 63 and 252 trading days ago ----
  let curveRows = $derived.by(() => {
    const out = [];
    for (const [name, sid] of TENORS) {
      const o = obs(sid);
      if (!o.length) continue;
      out.push({ tenor: name, value: o[o.length - 1][1], series: "Now" });
      if (o.length > 63) out.push({ tenor: name, value: o[o.length - 64][1], series: "3 months ago" });
      if (o.length > 252) out.push({ tenor: name, value: o[o.length - 253][1], series: "12 months ago" });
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
      width: 560,
      height: 260,
      marginLeft: 46,
      marginRight: 14,
      marginTop: 8,
      marginBottom: 34,
      style: { fontSize: "11px", background: "transparent", color: "#6a7280" },
      x: { label: null, domain: TENORS.map((t) => t[0]), tickSize: 0 },
      y: { label: null, grid: true, tickFormat: (d) => d + "%" },
      color: { domain: ["Now", "3 months ago", "12 months ago"], range: ["#1b1e23", "#6b7280", "#b9b3a6"], legend: true },
      marks: [
        Plot.line(curveRows, { x: "tenor", y: "value", stroke: "series", strokeWidth: 1.7 }),
        Plot.dot(curveRows, { x: "tenor", y: "value", fill: "series", r: 3 }),
      ],
    });
    curveEl.replaceChildren(chart);
    return () => chart.remove();
  });

  // ---- 2s10s history in basis points ----
  let s2Rows = $derived.by(() => {
    const o = obs("US.S6.SPREAD_2S10S");
    if (!o.length) return [];
    const [y, m, d] = o[o.length - 1][0].split("-").map(Number);
    const cut = `${y - 10}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
    return o.filter(([dd]) => dd >= cut).map(([dd, v]) => ({ date: new Date(dd + "T00:00:00"), value: Math.round(v * 1000) / 10 }));
  });
  let s2El = $state();
  $effect(() => {
    if (!s2El) return;
    if (!s2Rows.length) {
      s2El.replaceChildren();
      return;
    }
    const lastPt = s2Rows[s2Rows.length - 1];
    const chart = Plot.plot({
      width: 560,
      height: 220,
      marginLeft: 46,
      marginRight: 14,
      marginTop: 8,
      marginBottom: 28,
      style: { fontSize: "11px", background: "transparent", color: "#6a7280" },
      x: { label: null, ticks: 5 },
      y: { label: null, grid: true, tickFormat: (d) => d + " bp" },
      marks: [
        Plot.ruleY([0], { stroke: "#b9b3a6", strokeDasharray: "3,3" }),
        Plot.line(s2Rows, { x: "date", y: "value", stroke: "#2f5d8a", strokeWidth: 1.5 }),
        Plot.dot([lastPt], { x: "date", y: "value", fill: "#2f5d8a", r: 3 }),
      ],
    });
    s2El.replaceChildren(chart);
    return () => chart.remove();
  });

  let rbRows = $derived(sinceRows(["US.S6.UST_10Y", "US.S6.UST_10Y_REAL", "US.S6.BREAKEVEN_10Y"],
    ["10y nominal", "10y real", "10y breakeven"], 5));
  let rnRows = $derived(sinceRows(["US.S6.UST_10Y", "US.S6.RN_10Y"], ["10y nominal", "10y risk-neutral (ACM)"], 5));
  let tpRows = $derived(sinceRows(["US.S6.TERM_PREM_10Y"], ["10y term premium (ACM)"], 5));

  let dirRows = $derived([
    ["10y nominal", "US.S6.UST_10Y"], ["10y real", "US.S6.UST_10Y_REAL"], ["10y breakeven", "US.S6.BREAKEVEN_10Y"],
    ["10y term premium", "US.S6.TERM_PREM_10Y"], ["2y", "US.S6.UST_2Y"], ["3m bill", "US.S6.UST_3M"],
    ["2s10s", "US.S6.SPREAD_2S10S"], ["5y5y breakeven", "US.S6.BE_5Y5Y"], ["5y5y forward", "US.S6.FWD_5Y5Y"],
  ].map(([name, sid]) => ({ name, sid, m1: bpChg(sid, 21), m3: bpChg(sid, 63), m6: bpChg(sid, 126), y1: bpChg(sid, 252) })));

  let activeFlags = $derived(flags.filter((x) => x.active));
  let activeAuctions = $derived(auctions.slice(0, 12));
  let tile = (id) => ((board && board.tiles) || []).find((t) => t.id === id) || null;
  let policyTile = $derived(tile("policy_liquidity"));
  let inflationTile = $derived(tile("inflation"));
  let growthTile = $derived(tile("growth_slack"));
  let externalTile = $derived(tile("external"));
  let pct = (x) => (x === null || x === undefined ? "n/a" : fmt(x, 1));
  let bp = (x) => (x === null || x === undefined ? "n/a" : signed(x, 1) + " bp");
</script>

<h2 class="sec">US rate complex</h2>
<p class="lede">
  The whole rate complex: the policy rate and the path priced ahead of it, the bill and the front end, the curve to 30 years,
  real yields, breakevens, term premium and risk-neutral yields, spreads, supply and demand. The 10-year is the anchor view
  inside this page, not the page. Every leg is listed, including the ones that are missing and why. Rule version
  {rule.version}, trial {bench.trial_id || "RT-US-007"}.
</p>

<div class="stats">
  <div class="stat">
    <div class="k">Headline (earned)</div>
    <div class="v">{read.label}</div>
    <div class="s">10y nominal {fmt(dims.level?.value, 2)}%, {pct(dims.level?.percentile)}th percentile of ten years</div>
  </div>
  <div class="stat">
    <div class="k">10y real</div>
    <div class="v">{fmt(dims.real?.value, 2)}%</div>
    <div class="s">{dims.real?.label} &middot; {pct(dims.real?.percentile)}th percentile</div>
  </div>
  <div class="stat">
    <div class="k">10y breakeven</div>
    <div class="v">{fmt(dims.breakeven?.value, 2)}%</div>
    <div class="s">{dims.breakeven?.label} &middot; {pct(dims.breakeven?.percentile)}th percentile</div>
  </div>
  <div class="stat">
    <div class="k">10y term premium</div>
    <div class="v">{fmt(dims.term_premium?.value, 2)}%</div>
    <div class="s">{dims.term_premium?.label} &middot; {pct(dims.term_premium?.percentile)}th percentile (ACM)</div>
  </div>
  <div class="stat">
    <div class="k">Curve</div>
    <div class="v">{dims.curve?.label || "n/a"}</div>
    <div class="s">2s10s {bp(dims.curve?.spread_2s10s_bp)} &middot; 3m10y {bp(dims.curve?.spread_3m10y_bp)} &middot; 5s30s {bp(dims.curve?.spread_5s30s_bp)}</div>
  </div>
  <div class="stat">
    <div class="k">Priced path</div>
    <div class="v">{dims.priced_path?.label || "n/a"}</div>
    <div class="s">2y minus EFFR {bp(dims.priced_path?.two_year_minus_effr_bp)} &middot; 1y1y {fmt(dims.priced_path?.fwd_1y1y, 2)}%</div>
  </div>
  <div class="stat">
    <div class="k">Momentum, 63 days</div>
    <div class="v">{dims.momentum?.label || "n/a"}</div>
    <div class="s">10y {bp(dims.momentum?.chg63_bp)} &middot; real {bp(dims.momentum?.real_chg63_bp)} &middot; breakeven {bp(dims.momentum?.breakeven_chg63_bp)}</div>
  </div>
  <div class="stat">
    <div class="k">As of</div>
    <div class="v" style="font-size:18px">{fmtDate(read.as_of)}</div>
    <div class="s">Data cutoff {fmtDate(read.data_cutoff)} &middot; {ev.breadth || ""}</div>
  </div>
</div>

<h3 class="sub">The seven questions</h3>
<div class="qgrid">
  <article class="qcard">
    <h4>1. What is it?</h4>
    <p>The price of money in dollars across maturities and states of the world. It has seven parts: the policy rate and the
      path priced ahead of it, the bill and front end, the curve to 30 years, real yields, inflation compensation, the term
      premium, and the supply and demand for duration. The 10-year is the anchor leg, not the object.</p>
  </article>
  <article class="qcard">
    <h4>2. Where does it stand?</h4>
    <p>10y nominal <b>{fmt(dims.level?.value, 2)}%</b>, {pct(dims.level?.percentile)}th percentile of the last ten years.
      Real <b>{fmt(dims.real?.value, 2)}%</b> ({pct(dims.real?.percentile)}th). Breakeven <b>{fmt(dims.breakeven?.value, 2)}%</b>
      ({pct(dims.breakeven?.percentile)}th). Term premium <b>{fmt(dims.term_premium?.value, 2)}%</b>
      ({pct(dims.term_premium?.percentile)}th). 2s10s <b>{bp(dims.curve?.spread_2s10s_bp)}</b>, 3m10y {bp(dims.curve?.spread_3m10y_bp)},
      5s30s {bp(dims.curve?.spread_5s30s_bp)}, curvature {bp(dims.curve?.curvature_2s5s10s_bp)}.</p>
  </article>
  <article class="qcard">
    <h4>3. Which way is it going?</h4>
    <p>Over 63 trading days the 10y is <b>{dims.momentum?.label}</b> ({bp(dims.momentum?.chg63_bp)}): real {bp(dims.momentum?.real_chg63_bp)},
      breakeven {bp(dims.momentum?.breakeven_chg63_bp)}, term premium {bp(dims.momentum?.term_premium_chg63_bp)}.
      Curve momentum: {dims.curve_momentum?.label} (2s10s {bp(dims.curve_momentum?.spread_2s10s_chg63_bp)} over 63 days).
      The table below gives 1, 3, 6 and 12 month changes for every key leg.</p>
  </article>
  <article class="qcard">
    <h4>4. What is it made of?</h4>
    <p>Nominal <b>{fmt(dims.level?.value, 2)}</b> = real {fmt(dims.real?.value, 2)} + breakeven {fmt(dims.breakeven?.value, 2)}
      (residual {fmt(f.identities?.nominal_minus_real_minus_breakeven_pp, 3)} pp). 10y = risk-neutral {fmt(val("US.S6.RN_10Y"), 2)}
      + term premium {fmt(dims.term_premium?.value, 2)} (residual {fmt(f.identities?.nominal_minus_rn_minus_tp_pp, 3)} pp, rounding in the ACM columns).
      5y5y forward breakeven {fmt(f.be_5y5y, 2)}%; 5y5y forward nominal {fmt(dims.priced_path?.fwd_5y5y, 2)}%.
      2s10s = 10y minus 2y = {fmt(dims.level?.value, 2)} minus {fmt(val("US.S6.UST_2Y"), 2)} = {bp(dims.curve?.spread_2s10s_bp)}.</p>
  </article>
  <article class="qcard">
    <h4>5. What is moving it?</h4>
    <p>Policy rate {fmt(val("US.S4.EFFR"), 2)}% ({policyTile ? policyTile.label : "n/a"}). Growth and slack: {growthTile ? growthTile.label : "n/a"}.
      Inflation: {inflationTile ? inflationTile.label : "n/a"}. External: {externalTile ? externalTile.label : "n/a"}.
      Market pricing tile: {tile("market_pricing")?.label || "n/a"}. The links are on the Edges view: the six identities are
      arithmetic; the six hypotheses each carry a claim card and are not causal.</p>
  </article>
  <article class="qcard">
    <h4>6. How sure are we?</h4>
    <p>The yields are market prices and are not revised. The term premium and risk-neutral yields are ACM model estimates and
      move with the model. The breakeven is a market price, not a forecast. The forwards here are computed from par yields
      treated as zero-coupon: an approximation, labelled as such. TIPS real yields carry a liquidity premium. Auction results
      are shown as published; a few high-yield entries look inconsistent with the curve and are not used in any score.
      Missing legs: {missingLegs.map((m) => m.leg).join(", ")}.</p>
  </article>
  <article class="qcard">
    <h4>7. What is priced in?</h4>
    <p>Forwards: 1y1y <b>{fmt(dims.priced_path?.fwd_1y1y, 2)}%</b>, 2y1y {fmt(dims.priced_path?.fwd_2y1y, 2)}%, 5y5y
      {fmt(dims.priced_path?.fwd_5y5y, 2)}%. Risk-neutral 10y <b>{fmt(val("US.S6.RN_10Y"), 2)}%</b>, the average short rate the
      market prices over ten years. 2y minus EFFR {bp(dims.priced_path?.two_year_minus_effr_bp)} ({dims.priced_path?.label}).
      Breakeven 10y {fmt(dims.breakeven?.value, 2)}%, 5y5y forward breakeven {fmt(f.be_5y5y, 2)}%. These are break-evens,
      not forecasts.</p>
  </article>
  <article class="qcard">
    <h4>8. What would change this read?</h4>
    <p>Pre-registered flags, frozen in rule version {rule.version} before scoring. Active now: <b>{activeFlags.length ? activeFlags.map((x) => x.id).join(", ") : "none"}</b>.</p>
    <ul class="flaglist">
      {#each flags as x (x.id)}
        <li class={x.active ? "on" : ""}><span class="flagdot"></span><b>{x.id}</b> {x.text} <span class="small">(now {signed(x.value, 1)} {x.unit})</span></li>
      {/each}
    </ul>
  </article>
</div>

<h3 class="sub">Direction by horizon, basis points</h3>
<div class="table-wrap" style="max-height:none">
  <table class="data">
    <thead>
      <tr><th>Leg</th><th class="r">1 month</th><th class="r">3 months</th><th class="r">6 months</th><th class="r">12 months</th></tr>
    </thead>
    <tbody>
      {#each dirRows as r (r.sid)}
        <tr>
          <td>{r.name}</td>
          <td class="r">{r.m1 === null ? "n/a" : signed(r.m1, 1)}</td>
          <td class="r">{r.m3 === null ? "n/a" : signed(r.m3, 1)}</td>
          <td class="r">{r.m6 === null ? "n/a" : signed(r.m6, 1)}</td>
          <td class="r">{r.y1 === null ? "n/a" : signed(r.y1, 1)}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<div class="two">
  <div class="panel">
    <h4>Treasury curve, percent</h4>
    <div class="cap">Par yields now, 3 months ago and 12 months ago, {fmtDate(read.as_of)}.</div>
    <div class="chart" bind:this={curveEl}></div>
  </div>
  <div class="panel">
    <h4>2s10s spread, basis points, last ten years</h4>
    <div class="cap">10y minus 2y. Below zero is inverted. The rule reads the level, not a recession call.</div>
    <div class="chart" bind:this={s2El}></div>
  </div>
</div>

<div class="two">
  <div class="panel">
    <h4>10y nominal, real and breakeven, percent</h4>
    <div class="cap">Nominal equals real plus breakeven. Last five years.</div>
    <LineChart rows={rbRows} seriesNames={["10y nominal", "10y real", "10y breakeven"]} colors={["#1b1e23", "#2f5d8a", "#9c5636"]} unit="%" height={230} width={540} />
  </div>
  <div class="panel">
    <h4>10y nominal and risk-neutral yield, percent</h4>
    <div class="cap">The gap is the ACM term premium. Last five years.</div>
    <LineChart rows={rnRows} seriesNames={["10y nominal", "10y risk-neutral (ACM)"]} colors={["#1b1e23", "#2f5d8a"]} unit="%" height={230} width={540} />
  </div>
</div>

<div class="two">
  <div class="panel">
    <h4>10y term premium (ACM), percent</h4>
    <div class="cap">Model-based. Last five years.</div>
    <LineChart rows={tpRows} seriesNames={["10y term premium (ACM)"]} colors={["#9c5636"]} unit="%" height={210} width={540} legend={false} />
  </div>
  <div class="panel">
    <h4>How the rule scored</h4>
    <p class="small" style="margin-top:6px">
      Sample {bench.sample?.months} months. The label repeats last month's label in {fmt((bench.persistence_share || 0) * 100, 1)}% of months.
      Most frequent label: {bench.modal_label} ({fmt((bench.modal_share || 0) * 100, 1)}% of months). After a label change the 10y moved the
      same way three months later in {bench.hit_rate?.rate === null || bench.hit_rate?.rate === undefined ? "n/a" : fmt(bench.hit_rate.rate * 100, 0) + "%"}
      of cases (n = {bench.hit_rate?.n ?? "n/a"}, coin flip 50%). Reported as they are, not tuned.
    </p>
    <p class="small">
      Rule {rule.id} version {rule.version}. Trial {bench.trial_id}. Hash <span class="kv">{String(rule.sha256 || "").slice(0, 16)}</span>.
      {bench.vintage_policy}
    </p>
  </div>
</div>

<h3 class="sub">Every leg of the complex ({legs.length})</h3>
<div class="table-wrap" style="max-height:none">
  <table class="data legs">
    <thead>
      <tr><th>Part</th><th>Leg</th><th class="r">Latest</th><th>As of</th><th>Status</th><th>Source</th></tr>
    </thead>
    <tbody>
      {#each parts as part}
        {#each legs.filter((l) => l.part === part) as l (l.leg)}
          <tr>
            <td>{l.part}</td>
            <td>{l.leg}</td>
            <td class="r">{l.latest_value === null || l.latest_value === undefined ? "n/a" : fmt(l.latest_value, 2)}</td>
            <td>{l.latest_date ? fmtDate(l.latest_date) : "n/a"}</td>
            <td><span class="chip {l.status}">{l.status}</span></td>
            <td>
              {#if l.source_url}
                <a href={l.source_url} target="_blank" rel="noopener">{l.source}</a>
              {:else}
                {l.source}
              {/if}
              {#if l.source_series_id && l.adapter !== "derived"}<span class="small"> ({l.source_series_id})</span>{/if}
            </td>
          </tr>
        {/each}
      {/each}
      {#each missingLegs as m}
        <tr class="missingrow">
          <td>{m.part}</td>
          <td>{m.leg}</td>
          <td class="r">n/a</td>
          <td>n/a</td>
          <td><span class="chip missing">missing</span></td>
          <td class="small">{m.reason}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<h3 class="sub">Supply and demand: recent Treasury auctions</h3>
<p class="small" style="max-width:80ch">
  Bid-to-cover is total bids divided by the amount accepted. Dealer share is the share primary dealers had to take; a higher
  share means less demand elsewhere. Indirect share includes foreign official and other indirect bidders. High yield is shown
  as published; a few entries look inconsistent with the market curve and are not used in any score. Source:
  Treasury FiscalData auctions query.
</p>
<div class="table-wrap" style="max-height:none">
  <table class="data">
    <thead>
      <tr><th>Auction</th><th>Security</th><th class="r">Bid-to-cover</th><th class="r">Dealer share</th><th class="r">Indirect share</th><th class="r">High yield, %</th><th class="r">Offering, $bn</th></tr>
    </thead>
    <tbody>
      {#each activeAuctions as a}
        <tr>
          <td>{fmtDate(a.auction_date)}</td>
          <td>{a.security_term} {a.security_type}</td>
          <td class="r">{fmt(a.bid_to_cover, 2)}</td>
          <td class="r">{a.dealer_share === null ? "n/a" : fmt(a.dealer_share * 100, 1) + "%"}</td>
          <td class="r">{a.indirect_share === null ? "n/a" : fmt(a.indirect_share * 100, 1) + "%"}</td>
          <td class="r">{a.high_yield === null ? "n/a" : fmt(a.high_yield, 3)}</td>
          <td class="r">{a.offering_amt === null ? "n/a" : fmt(a.offering_amt / 1e9, 1)}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<h3 class="sub">The rule text, frozen at version {rule.version}</h3>
<details class="prov" open>
  <summary>{rule.id}: {rule.title}</summary>
  <p class="small">{rule.text}</p>
</details>
<p class="small">
  Sources: US Treasury daily par yield curves (nominal and real), NY Fed ACM term premium file, NY Fed EFFR, Treasury
  FiscalData auctions. Derived legs are computed by the desk from those series (docs/13 section 3). Rule and leg
  definitions: docs/13. The full leg list, including gaps, is the table above.
</p>
