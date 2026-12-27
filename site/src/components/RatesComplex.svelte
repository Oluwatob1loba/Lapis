<script>
  import TimeChart from "./TimeChart.svelte";
  import CurveChart from "./CurveChart.svelte";
  import { fmt, signed, fmtDate, shortName } from "../lib/format.js";
  import { showTip, hideTip } from "../lib/tip.svelte.js";

  // US rate complex: an interactive instrument, not a report (docs/13, ship gate fixes 1 to 8).
  // Hover any number or chart for its meaning; click a tenor or a leg to focus the charts.
  // The seven questions and "what would change this read" are visible without a click.
  let { rates, seriesMap, board, annotate = (s) => s, terms = [] } = $props();

  const TENORS = [
    ["3m", "3m", "US.S6.UST_3M"],
    ["6m", "6m", "US.S6.UST_6M"],
    ["1y", "1y", "US.S6.UST_1Y"],
    ["2y", "2y", "US.S6.UST_2Y"],
    ["3y", "3y", "US.S6.UST_3Y"],
    ["5y", "5y", "US.S6.UST_5Y"],
    ["7y", "7y", "US.S6.UST_7Y"],
    ["10y", "10y", "US.S6.UST_10Y"],
    ["20y", "20y", "US.S6.UST_20Y"],
    ["30y", "30y", "US.S6.UST_30Y"],
  ];
  const PART_SHORT = {
    "Policy rate and path": "Policy",
    "Bill and front end": "Front end",
    Curve: "Curve",
    "Real yields": "Real",
    Breakevens: "Breakevens",
    "Term premium and risk-neutral": "Term premium",
    "Spreads and curvature": "Spreads",
    "Supply and demand": "Supply",
    "Cross-checks": "Cross-checks",
  };
  const VEC_FOR_TAB = { decomp: "level", rn: "term_premium", tp: "term_premium", curve: "curve", fwd: "priced_path", be5y5y: "breakeven" };
  const TAB_FOR_SERIES = {
    "US.S6.UST_10Y": "decomp",
    "US.S6.UST_10Y_REAL": "decomp",
    "US.S6.BREAKEVEN_10Y": "decomp",
    "US.S6.RN_10Y": "rn",
    "US.S6.TERM_PREM_10Y": "tp",
    "US.S6.SPREAD_2S10S": "curve",
    "US.S6.FWD_1Y1Y": "fwd",
    "US.S6.FWD_2Y1Y": "fwd",
    "US.S6.FWD_5Y5Y": "fwd",
    "US.S6.BE_5Y5Y": "be5y5y",
  };

  let read = $derived(rates.read || {});
  let ev = $derived(read.evidence || {});
  let f = $derived(ev.features || {});
  let dims = $derived(f.dimensions || {});
  let flags = $derived(f.flags || []);
  let legs = $derived(rates.legs || []);
  let missingLegs = $derived(rates.missing_legs || []);
  let auctions = $derived(rates.auctions || []);
  let auctionGroups = $derived(rates.auction_groups || []);
  let auctionGroup = $state("Nominal");
  let bench = $derived(rates.benchmark || {});
  let rule = $derived(rates.rule || {});
  let parts = $derived([...new Set(legs.map((l) => l.part))]);
  let legBySid = $derived(Object.fromEntries(legs.map((l) => [l.series_id, l])));
  let termById = $derived(Object.fromEntries((terms || []).map((t) => [t.id, t])));
  let G = (id) => termById[id] || null;
  let gt = (id, patch) => ({ ...(G(id) || { label: id }), ...patch });

  // ---- interaction state ----
  let selId = $state("US.S6.UST_10Y");
  let activeKey = $state("level");
  let tab = $state("decomp");
  let partFilter = $state("All");
  let hoverDate = $state(null);
  let hoverTenor = $state(null);
  let legTableEl = $state();

  // ---- series helpers ----
  let obs = (sid) => ((seriesMap && seriesMap[sid]) || {}).observations || [];
  let meta = (sid) => (seriesMap && seriesMap[sid]) || {};
  let last = (sid) => {
    const o = obs(sid);
    return o.length ? o[o.length - 1] : null;
  };
  let isBp = (sid) => sid.startsWith("US.S6.SPREAD_") || sid.startsWith("US.S6.CURV_");
  let isPctile = (sid) => meta(sid).units === "percentile";
  let unitOfMeta = (sid) => meta(sid).units || "";
  let isLevel = (sid) => ["USD million", "USD billion", "thousands", "index", "CNY per USD"].includes(unitOfMeta(sid));
  let conv = (sid, v) => (isBp(sid) ? v * 100 : v);
  let unitOf = (sid) => (isBp(sid) ? " bp" : isPctile(sid) ? "" : isLevel(sid) ? " " + unitOfMeta(sid) : "%");
  let digitsOf = (sid) => (isBp(sid) ? 0 : isPctile(sid) ? 1 : unitOfMeta(sid) === "index" ? 2 : unitOfMeta(sid) === "CNY per USD" ? 3 : 2);
  let fmtVal = (sid, v) => (v === null || v === undefined ? "n/a" : fmt(conv(sid, v), digitsOf(sid)) + unitOf(sid));
  let signedLevel = (v, d = 0) => {
    if (v === null || v === undefined) return "n/a";
    const n = Number(v);
    return (n > 0 ? "+" : "") + n.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
  };
  let nameOf = (sid) => (legBySid[sid] ? legBySid[sid].leg : shortName(sid, seriesMap));
  let tenorOfSeries = (sid) => {
    const t = TENORS.find((x) => x[2] === sid);
    return t ? t[0] : null;
  };
  let seriesOfTenor = (key) => {
    const t = TENORS.find((x) => x[0] === key);
    return t ? t[2] : null;
  };

  function cutFor(o, years) {
    const [y, m, d] = o[o.length - 1][0].split("-").map(Number);
    return `${y - years}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
  }
  function multiRows(items, years = 5) {
    const out = [];
    for (const [name, sid] of items) {
      const o = obs(sid);
      if (!o.length) continue;
      const cut = cutFor(o, years);
      for (const [dd, v] of o) if (dd >= cut) out.push({ date: new Date(dd + "T00:00:00"), value: conv(sid, v), series: name });
    }
    return out;
  }
  // 1, 3, 6 and 12 month changes, all four at the same size on every vector item.
  function changesFor(sid) {
    const o = obs(sid);
    const out = [];
    for (const [n, lab] of [[21, "1m"], [63, "3m"], [126, "6m"], [252, "12m"]]) {
      if (o.length > n) {
        const d = o[o.length - 1][1] - o[o.length - 1 - n][1];
        if (isLevel(sid)) {
          out.push({ lab, v: Math.round(d * 100) / 100, unit: " " + unitOfMeta(sid), level: true });
        } else {
          const v = isPctile(sid) ? Math.round(d * 10) / 10 : Math.round(d * 1000) / 10;
          out.push({ lab, v, unit: isPctile(sid) ? " pts" : " bp" });
        }
      } else {
        out.push({ lab, v: null, unit: isLevel(sid) ? " " + unitOfMeta(sid) : isPctile(sid) ? " pts" : " bp", level: isLevel(sid) });
      }
    }
    return out;
  }

  // ---- selection ----
  function selectLeg(sid, syncVec = true) {
    selId = sid;
    if (sid === "US.RC.AUCTIONS") return;
    const t = TAB_FOR_SERIES[sid];
    if (t) {
      tab = t;
      if (syncVec) activeKey = VEC_FOR_TAB[t] || activeKey;
    }
  }
  function focusDim(v) {
    activeKey = v.key;
    selectLeg(v.sid, false);
  }
  function pickTenor(key) {
    const sid = seriesOfTenor(key);
    if (sid) selectLeg(sid);
  }
  function pickTab(id) {
    tab = id;
    activeKey = VEC_FOR_TAB[id] || activeKey;
  }
  function openLegTable() {
    requestAnimationFrame(() => legTableEl && legTableEl.scrollIntoView({ behavior: "smooth", block: "start" }));
  }

  // ---- selected leg ----
  let selLeg = $derived(legBySid[selId] || null);
  let selLast = $derived(last(selId));
  let selValue = $derived(selLast ? fmtVal(selId, selLast[1]) : "n/a");
  let selRows = $derived.by(() => {
    const o = obs(selId);
    if (!o.length) return [];
    const cut = cutFor(o, 5);
    const nm = nameOf(selId);
    const out = [];
    for (const [dd, v] of o) if (dd >= cut) out.push({ date: new Date(dd + "T00:00:00"), value: conv(selId, v), series: nm });
    return out;
  });
  let changes = $derived(changesFor(selId));
  let selTenor = $derived(tenorOfSeries(selId));
  let hotTenorKey = $derived(hoverTenor ?? selTenor);

  // ---- curve ----
  let curveTenors = $derived(TENORS.filter(([, , sid]) => obs(sid).length).map(([k, l]) => [k, l]));
  let curveRows = $derived.by(() => {
    const out = [];
    for (const [key, , sid] of TENORS) {
      const o = obs(sid);
      if (!o.length) continue;
      out.push({ tenor: key, value: o[o.length - 1][1], series: "Now" });
      if (o.length > 63) out.push({ tenor: key, value: o[o.length - 64][1], series: "3 months ago" });
      if (o.length > 252) out.push({ tenor: key, value: o[o.length - 253][1], series: "12 months ago" });
    }
    return out;
  });

  // ---- compare tabs ----
  let tabs = $derived([
    {
      id: "decomp",
      label: "10y parts",
      items: [["10y nominal", "US.S6.UST_10Y"], ["10y real", "US.S6.UST_10Y_REAL"], ["10y breakeven", "US.S6.BREAKEVEN_10Y"]],
      colors: ["#1b1e23", "#2f5d8a", "#9c5636"],
      unit: "%",
      digits: 2,
      note: `Nominal = real + breakeven. Residual ${fmt(f.identities?.nominal_minus_real_minus_breakeven_pp, 3)} pp.`,
    },
    {
      id: "rn",
      label: "Risk-neutral",
      items: [["10y nominal", "US.S6.UST_10Y"], ["10y risk-neutral (ACM)", "US.S6.RN_10Y"]],
      colors: ["#1b1e23", "#2f5d8a"],
      unit: "%",
      digits: 2,
      note: `The gap is the ACM term premium. Residual ${fmt(f.identities?.nominal_minus_rn_minus_tp_pp, 3)} pp, ACM rounding.`,
    },
    {
      id: "tp",
      label: "Term premium",
      items: [["10y term premium (ACM)", "US.S6.TERM_PREM_10Y"]],
      colors: ["#9c5636"],
      unit: "%",
      digits: 2,
      note: "ACM model estimate. Moves with the model.",
    },
    {
      id: "curve",
      label: "2s10s",
      items: [["2s10s", "US.S6.SPREAD_2S10S"]],
      colors: ["#2f5d8a"],
      unit: " bp",
      digits: 0,
      note: "10y minus 2y, basis points. Below zero is inverted.",
    },
    {
      id: "fwd",
      label: "Forwards",
      items: [["1y1y", "US.S6.FWD_1Y1Y"], ["2y1y", "US.S6.FWD_2Y1Y"], ["5y5y", "US.S6.FWD_5Y5Y"]],
      colors: ["#1b1e23", "#2f5d8a", "#9c5636"],
      unit: "%",
      digits: 2,
      note: "Par yields treated as zero-coupon: an approximation.",
    },
    {
      id: "be5y5y",
      label: "5y5y breakeven",
      items: [["5y5y forward breakeven", "US.S6.BE_5Y5Y"]],
      colors: ["#9c5636"],
      unit: "%",
      digits: 2,
      note: "Inflation compensation for the five years starting in five years. Not a forecast.",
    },
  ]);
  let tabObj = $derived(tabs.find((t) => t.id === tab) || tabs[0]);
  let tabRows = $derived(multiRows(tabObj.items, 5));
  let tabHighlight = $derived.by(() => {
    if (selId === "US.S6.UST_10Y") return null;
    const hit = tabObj.items.find(([, s]) => s === selId);
    return hit ? hit[0] : null;
  });

  // ---- state vector ----
  let pct = (x) => (x === null || x === undefined ? "n/a" : fmt(x, 1));
  let bp = (x) => (x === null || x === undefined ? "n/a" : signed(x, 1) + " bp");
  let pctileText = (x) => `${pct(x)}th percentile, 10-year window`;
  let pricedNote = (word) => (word === "Hikes" ? "Hikes (market pricing, not a forecast)" : word);
  let vec = $derived([
    {
      key: "level",
      label: "10y level",
      word: dims.level?.label,
      num: fmt(dims.level?.value, 2) + "%",
      sub: pctileText(dims.level?.percentile),
      sid: "US.S6.UST_10Y",
      tip: {
        label: "10y level",
        plain: "The 10-year Treasury yield, the anchor leg of the complex.",
        how_to_read: "Percentile of the last ten years: 80 or above reads High, 20 or below reads Low, in between Mid. It describes the level, not the direction.",
        technical: "US.S6.UST_10Y, Treasury daily par yield curve. Rule US.R1.RATES v1.0.",
      },
    },
    {
      key: "real",
      label: "10y real",
      word: dims.real?.label,
      num: fmt(dims.real?.value, 2) + "%",
      sub: pctileText(dims.real?.percentile),
      sid: "US.S6.UST_10Y_REAL",
      tip: gt("real_yield", {
        label: "10y real yield",
        how_to_read: "The 10-year TIPS yield. Percentile of the last ten years: 80 or above reads High, 20 or below Low.",
      }),
    },
    {
      key: "breakeven",
      label: "Breakeven",
      word: dims.breakeven?.label,
      num: fmt(dims.breakeven?.value, 2) + "%",
      sub: pctileText(dims.breakeven?.percentile),
      sid: "US.S6.BREAKEVEN_10Y",
      tip: gt("breakeven", {
        label: "10y breakeven",
        how_to_read: "10y nominal minus 10y real. Percentile of the last ten years. Not a forecast.",
      }),
    },
    {
      key: "term_premium",
      label: "Term premium",
      word: dims.term_premium?.label,
      num: fmt(dims.term_premium?.value, 2) + "%",
      sub: pctileText(dims.term_premium?.percentile),
      sid: "US.S6.TERM_PREM_10Y",
      tip: gt("term_premium", {
        label: "10y term premium",
        how_to_read: "ACM 10-year term premium, a model estimate. Percentile of the model sample. Positive means investors ask extra for lending long.",
      }),
    },
    {
      key: "curve",
      label: "Curve",
      word: dims.curve?.label,
      num: `2s10s ${bp(dims.curve?.spread_2s10s_bp)}`,
      sub: `3m10y ${signed(dims.curve?.spread_3m10y_bp, 1)} · 5s30s ${signed(dims.curve?.spread_5s30s_bp, 1)} bp`,
      sid: "US.S6.SPREAD_2S10S",
      tip: gt("treasury_curve", {
        label: "Curve, 2s10s",
        how_to_read: "2s10s below zero is Inverted, under 50 bp is Flat, 50 bp or more is Steep. Curvature is 2 times the 5y minus 2y and 10y.",
      }),
    },
    {
      key: "priced_path",
      label: "Priced path",
      word: pricedNote(dims.priced_path?.label),
      num: `2y \u2212 EFFR ${bp(dims.priced_path?.two_year_minus_effr_bp)}`,
      sub: `1y1y ${fmt(dims.priced_path?.fwd_1y1y, 2)}% · 5y5y ${fmt(dims.priced_path?.fwd_5y5y, 2)}%`,
      sid: "US.S6.FWD_5Y5Y",
      tip: {
        label: "Priced path",
        plain: "What the market prices for the policy rate: the 2-year yield minus the effective fed funds rate, and forwards further out. Market pricing, not a forecast.",
        how_to_read: "2y at least 25 bp above EFFR reads Hikes, at least 25 bp below reads Cuts, otherwise On hold. Forwards are computed from par yields treated as zero-coupon.",
        technical: "US.S6.UST_2Y minus US.S4.EFFR; forwards US.S6.FWD_1Y1Y, FWD_2Y1Y, FWD_5Y5Y.",
      },
    },
    {
      key: "momentum",
      label: "Momentum",
      word: dims.momentum?.label,
      num: `10y ${bp(dims.momentum?.chg63_bp)} / 63d`,
      sub: `real ${signed(dims.momentum?.real_chg63_bp, 1)} · breakeven ${signed(dims.momentum?.breakeven_chg63_bp, 1)} bp`,
      sid: "US.S6.UST_10Y",
      tip: {
        label: "Momentum, 63 trading days",
        plain: "The change in the 10-year yield over about three months.",
        how_to_read: "Up 15 bp or more reads Rising, down 15 bp or more reads Falling, otherwise Range-bound. The driver says whether the real yield or the breakeven moved more.",
        technical: "63 trading days is about three months. US.S6.UST_10Y, UST_10Y_REAL, BREAKEVEN_10Y.",
      },
    },
    {
      key: "curve_momentum",
      label: "Curve momentum",
      word: dims.curve_momentum?.label,
      num: `2s10s ${bp(dims.curve_momentum?.spread_2s10s_chg63_bp)} / 63d`,
      sub: "10y minus 2y",
      sid: "US.S6.SPREAD_2S10S",
      tip: {
        label: "Curve momentum, 63 trading days",
        plain: "The change in the 2s10s spread over about three months.",
        how_to_read: "Wider by 10 bp or more is Steepening, narrower by 10 bp or more is Flattening, otherwise Stable.",
        technical: "US.S6.SPREAD_2S10S change over 63 trading days. Rule US.R1.RATES v1.0.",
      },
    },
  ]);
  let statusOf = (sid) => legBySid[sid] || null;
  let vecWithStatus = $derived(vec.map((v) => ({ ...v, st: statusOf(v.sid) })));
  let staleLegs = $derived(legs.filter((l) => l.stale));
  let closedLegs = $derived(legs.filter((l) => l.closed_series));
  let expectedNotes = $derived([...new Set(legs.map((l) => l.expected_note).filter(Boolean))]);
  let provisionalLegs = $derived(legs.filter((l) => l.provisional));
  let activeFlags = $derived(flags.filter((x) => x.active));
  let chanceText = $derived(
    bench.chance_rate === null || bench.chance_rate === undefined
      ? "n/a"
      : `${fmt(bench.chance_rate * 100, 1)}% (5th to 95th percentile ${fmt(bench.chance_p05 * 100, 1)} to ${fmt(bench.chance_p95 * 100, 1)}%)`
  );

  let headlineTip = $derived({
    label: "Headline, earned",
    plain: "The one-word summary the rule earns from the 10-year yield's percentile.",
    how_to_read: "High when the 10-year is at or above the 80th percentile of ten years, Low at or below the 20th, otherwise Mid. It describes the level, not the direction. Data cutoff " + fmtDate(read.data_cutoff) + ".",
    technical: `Rule ${rule.id} version ${rule.version}, trial ${bench.trial_id || "RT-US-007"}, hash ${String(rule.sha256 || "").slice(0, 16)}.`,
  });
  let flagTip = (x) => ({
    label: `${x.id}: ${x.text}`,
    plain: x.active ? "Active now: this pre-registered change condition is met." : "Not active now.",
    how_to_read: `Current value ${signed(x.value, 1)} ${x.unit}. The flag trips when the move reaches the threshold in the text.`,
    technical: `Frozen in rule ${rule.id} version ${rule.version} before scoring (docs/13).`,
  });
  let legTip = (l) => {
    const lv = last(l.series_id);
    const chain = (l.parents || []).map((p) => p.leg).join(", ");
    return {
      label: l.leg,
      plain: l.status === "present" ? `As published by ${l.source}.` : "Derived by the desk from other legs.",
      how_to_read:
        (lv ? `Latest ${fmtVal(l.series_id, lv[1])} on ${fmtDate(lv[0])}. ` : "No stored observations. ") +
        (l.status === "derived" && chain ? `Parents: ${chain}. ` : "") +
        (l.closed_series ? `Closed series, ends ${fmtDate(l.latest_date)}. ${l.closed_note || ""} ` : "") +
        (l.stale ? `Stale: ${l.stale_reason || "outside its expected release window"}. ` : "") +
        (l.provisional ? "Provisional print. " : "") +
        (l.break_marker ? `Break marker: ${l.break_marker}. ` : ""),
      technical: l.source_series_id ? `Series ${l.series_id}; ${l.adapter === "derived" ? "formula" : "source key"} ${l.source_series_id}.` : `Series ${l.series_id}.`,
    };
  };
  let missingTip = (m) => ({
    label: m.leg,
    plain: "Not on the desk yet. Shown as a gap; not proxied.",
    how_to_read: "See the leg table for the reason.",
    technical: m.reason,
  });

  let shownLegs = $derived(partFilter === "All" ? legs : legs.filter((l) => l.part === partFilter));
  let shownMissing = $derived(partFilter === "All" ? missingLegs : missingLegs.filter((m) => m.part === partFilter));
  let shownAuctions = $derived(
    auctions.filter((a) => (a.auction_group || "Nominal") === auctionGroup).slice(0, 30)
  );
  let activeGroup = $derived(auctionGroups.find((g) => g.group === auctionGroup) || null);
</script>

<div class="rc-head">
  <div>
    <h2 class="sec">US rate complex</h2>
    <div class="rc-meta">
      As of {fmtDate(read.as_of)} &middot; {legs.length} of {legs.length + missingLegs.length} legs present
      &middot; {missingLegs.length} gaps &middot; rule {rule.id} v{rule.version} &middot; trial {bench.trial_id || "RT-US-007"}
    </div>
    <div class="rc-how">Hover for meaning. Click a tenor or a leg to focus the charts.</div>
  </div>
  <button type="button" class="rc-badge" onmouseenter={(e) => showTip(headlineTip, e.currentTarget)} onmouseleave={hideTip} onfocus={(e) => showTip(headlineTip, e.currentTarget)} onblur={hideTip}>
    <span class="rk">Headline</span>
    <span class="rv">10-year yield: {read.label} against the last 10 years</span>
  </button>
</div>

<div class="vecrow">
  {#each vecWithStatus as v (v.key)}
    <button
      class="vchip"
      class:on={activeKey === v.key}
      onclick={() => focusDim(v)}
      onmouseenter={(e) => showTip(v.tip, e.currentTarget)}
      onmouseleave={hideTip}
      onfocus={(e) => showTip(v.tip, e.currentTarget)}
      onblur={hideTip}
    >
      <span class="vk">{v.label}</span>
      <span class="vw">{v.word || "n/a"}</span>
      <span class="vn">{v.num}</span>
      <span class="vs">{v.sub}</span>
      <span class="vstatus">
        as of {v.st?.latest_date ? fmtDate(v.st.latest_date) : "n/a"}
        {#if v.st?.stale}<span class="vbadge stale">stale: {v.st.stale_reason || "outside its expected release window"}</span>{/if}
        {#if v.st?.provisional}<span class="vbadge prov">provisional</span>{/if}
      </span>
      <span class="vchg">
        {#each changesFor(v.sid) as c (c.lab)}
          <span title={`Change over ${c.lab === "1m" ? "1 month" : c.lab === "3m" ? "3 months" : c.lab === "6m" ? "6 months" : "12 months"}`}>
            {c.lab} {c.v === null ? "n/a" : (c.level ? signedLevel(c.v, 0) : signed(c.v, 1)) + c.unit}
          </span>
        {/each}
      </span>
    </button>
  {/each}
</div>

<div class="flagstrip">
  <span class="fs-k">Active change flags</span>
  {#each activeFlags as x (x.id)}
    <button
      class="fchip"
      onclick={() => openLegTable()}
      onmouseenter={(e) => showTip(flagTip(x), e.currentTarget)}
      onmouseleave={hideTip}
      onfocus={(e) => showTip(flagTip(x), e.currentTarget)}
      onblur={hideTip}
    >
      <span class="flagdot"></span>{x.text} <span class="fcode">{x.id}</span>
    </button>
  {/each}
  {#if !activeFlags.length}<span class="fs-note">none active now</span>{/if}
</div>

<div class="rc-grid">
  <div class="panel">
    <div class="panel-head">
      <h4>Treasury curve, percent</h4>
      <span class="small">now, 3 months ago, 12 months ago &middot; click a tenor</span>
    </div>
    <CurveChart tenors={curveTenors} rows={curveRows} selected={selTenor} hot={hotTenorKey} height={262} onpick={pickTenor} onhover={(t) => (hoverTenor = t)} />
  </div>

  <div class="panel sl">
    <div class="panel-head">
      <h4>Selected leg</h4>
      <span class="small">{selLeg ? selLeg.part : ""}</span>
    </div>
    {#if selId === "US.RC.AUCTIONS"}
      <div class="sl-name">Treasury auctions</div>
      <p class="small">2y, 10y and 30y auction results are stored as rows, not as a yield series.</p>
      <button class="btn" onclick={() => openLegTable()}>Open auctions table</button>
    {:else if selLeg}
      <div class="sl-title">
        <span class="sl-name">{selLeg.leg}</span>
        <span class="chip {selLeg.status}">{selLeg.status}</span>
        {#if selLeg.closed_series}<span class="vbadge prov">closed series</span>{/if}
        {#if selLeg.stale}<span class="vbadge stale">stale: {selLeg.stale_reason || "outside its expected release window"}</span>{/if}
        {#if selLeg.provisional}<span class="vbadge prov">provisional</span>{/if}
        {#if selLeg.break_marker}<span class="vbadge prov">break: pre-2020 basis</span>{/if}
      </div>
      <div class="sl-val">
        <span class="big">{selValue}</span>
        {#each changes as c}
          <span class="chg" title={`Change over ${c.lab === "1m" ? "1 month" : c.lab === "3m" ? "3 months" : c.lab === "6m" ? "6 months" : "12 months"}`}>{c.lab} {c.v === null ? "n/a" : (c.level ? signedLevel(c.v, 0) : signed(c.v, 1)) + c.unit}</span>
        {/each}
      </div>
      {#if selRows.length}
        <TimeChart
          rows={selRows}
          seriesNames={[nameOf(selId)]}
          colors={["#1b1e23"]}
          unit={unitOf(selId)}
          digits={digitsOf(selId)}
          height={200}
          note={`Source: ${selLeg.source}. Last five years.`}
          shared={hoverDate}
          onhover={(ms) => (hoverDate = ms)}
        />
      {:else}
        <div class="missing-box">No stored observations for {selId}.</div>
      {/if}
      <div class="sl-meta">
        {#if selLeg.source_url}
          <a href={selLeg.source_url} target="_blank" rel="noopener">{selLeg.source}</a>
        {:else}
          <span>{selLeg.source}</span>
        {/if}
        <span title={selLeg.series_id + (selLeg.source_series_id ? " | " + selLeg.source_series_id : "")}>Series record</span>
        <span>{selLeg.latest_date ? fmtDate(selLeg.latest_date) : "n/a"}</span>
        {#if selLeg.published_basis}<span>basis: {selLeg.published_basis}</span>{/if}
      </div>
      {#if selLeg.closed_series}
        <div class="sl-meta"><span class="small">Closed series, not late. {selLeg.closed_note || ""}</span></div>
      {/if}
      {#if selLeg.break_marker}
        <div class="sl-meta"><span class="small">Break marker: {selLeg.break_marker}</span></div>
      {/if}
      {#if selLeg.parents && selLeg.parents.length}
        <div class="sl-parents">
          <span class="pk">Derived from</span>
          {#each selLeg.parents as p, i (p.series_id)}
            {#if i > 0}<span class="psep"> · </span>{/if}
            <button class="plink" onclick={() => selectLeg(p.series_id)}>{p.leg}</button>
            {#if p.source_url}<a href={p.source_url} target="_blank" rel="noopener">{p.source}</a>{:else}<span>{p.source}</span>{/if}
          {/each}
        </div>
      {/if}
    {:else}
      <div class="missing-box">Pick a leg.</div>
    {/if}
  </div>
</div>

<div class="panel">
  <div class="panel-head">
    <h4>Compare</h4>
    <div class="tabs">
      {#each tabs as t (t.id)}
        <button class:on={tab === t.id} onclick={() => pickTab(t.id)}>{t.label}</button>
      {/each}
    </div>
  </div>
  <TimeChart
    rows={tabRows}
    seriesNames={tabObj.items.map(([n]) => n)}
    colors={tabObj.colors}
    unit={tabObj.unit}
    digits={tabObj.digits}
    height={230}
    note={tabObj.note}
    highlight={tabHighlight}
    shared={hoverDate}
    onhover={(ms) => (hoverDate = ms)}
  />
</div>

<div class="legbar">
  <button class:on={partFilter === "All"} onclick={() => (partFilter = "All")}>All</button>
  {#each parts as p (p)}
    <button class:on={partFilter === p} onclick={() => (partFilter = p)}>{PART_SHORT[p] || p}</button>
  {/each}
  <span class="note">{shownLegs.length + shownMissing.length} shown &middot; hover for source, click to focus</span>
</div>
<div class="legchips">
  {#each shownLegs as l (l.series_id)}
    <button
      class="lchip"
      class:sel={l.series_id === selId}
      class:hot={l.series_id !== selId && hoverTenor && tenorOfSeries(l.series_id) === hoverTenor}
      onclick={() => selectLeg(l.series_id)}
      onmouseenter={(e) => {
        hoverTenor = tenorOfSeries(l.series_id);
        showTip(legTip(l), e.currentTarget);
      }}
      onmouseleave={() => {
        hoverTenor = null;
        hideTip();
      }}
      onfocus={(e) => {
        hoverTenor = tenorOfSeries(l.series_id);
        showTip(legTip(l), e.currentTarget);
      }}
      onblur={() => {
        hoverTenor = null;
        hideTip();
      }}
    >
      <span class="dot {l.status}"></span>{l.leg}
      {#if l.stale}<span class="vbadge stale">stale</span>{/if}
      {#if l.provisional}<span class="vbadge prov">provisional</span>{/if}
      {#if l.closed_series}<span class="vbadge prov">closed series</span>{/if}
      {#if l.break_marker}<span class="vbadge prov">break</span>{/if}
    </button>
  {/each}
  {#each shownMissing as m (m.leg)}
    <button
      class="lchip miss"
      onclick={openLegTable}
      onmouseenter={(e) => showTip(missingTip(m), e.currentTarget)}
      onmouseleave={hideTip}
      onfocus={(e) => showTip(missingTip(m), e.currentTarget)}
      onblur={hideTip}
    >
      <span class="dot missing"></span>{m.leg}
    </button>
  {/each}
</div>

<section class="qblocks" aria-label="Seven questions and what would change this read">
  <h3 class="qh">1. What is it?</h3>
  <p>The price of money in dollars across maturities and states of the world. Seven parts: policy rate and expected path, bill and front end, curve 2y to 30y, real yields, breakevens, term premium and risk-neutral yields, spreads and curvature, supply and demand. The 10-year is the anchor leg, not the object.</p>

  <h3 class="qh">2. Where does it stand?</h3>
  <p>10y nominal <b>{fmt(dims.level?.value, 2)}%</b> ({pctileText(dims.level?.percentile)}). Real <b>{fmt(dims.real?.value, 2)}%</b> ({pctileText(dims.real?.percentile)}). Breakeven <b>{fmt(dims.breakeven?.value, 2)}%</b> ({pctileText(dims.breakeven?.percentile)}). Term premium <b>{fmt(dims.term_premium?.value, 2)}%</b> ({pctileText(dims.term_premium?.percentile)}). 2s10s <b>{bp(dims.curve?.spread_2s10s_bp)}</b>, 3m10y {bp(dims.curve?.spread_3m10y_bp)}, 5s30s {bp(dims.curve?.spread_5s30s_bp)}, curvature {bp(dims.curve?.curvature_2s5s10s_bp)}. Board tile reads: <b>{read.label}</b>.</p>

  <h3 class="qh">3. Which way is it going?</h3>
  <p>Over 63 trading days the 10y is <b>{dims.momentum?.label}</b> ({bp(dims.momentum?.chg63_bp)}): real {bp(dims.momentum?.real_chg63_bp)}, breakeven {bp(dims.momentum?.breakeven_chg63_bp)}, term premium {bp(dims.momentum?.term_premium_chg63_bp)}. Curve momentum: {dims.curve_momentum?.label} (2s10s {bp(dims.curve_momentum?.spread_2s10s_chg63_bp)} over 63 days). The 1, 3, 6 and 12 month changes sit on every vector item above.</p>

  <h3 class="qh">4. What is it made of?</h3>
  <p>Nominal {fmt(dims.level?.value, 2)} = real {fmt(dims.real?.value, 2)} + breakeven {fmt(dims.breakeven?.value, 2)} (residual {fmt(f.identities?.nominal_minus_real_minus_breakeven_pp, 3)} pp). 10y = risk-neutral {fmt(last("US.S6.RN_10Y")?.[1], 2)} + term premium {fmt(dims.term_premium?.value, 2)} (residual {fmt(f.identities?.nominal_minus_rn_minus_tp_pp, 3)} pp, rounding in the ACM columns; term premium is a model estimate). 5y5y forward breakeven {fmt(f.be_5y5y, 2)}%; 5y5y forward nominal {fmt(dims.priced_path?.fwd_5y5y, 2)}%.</p>

  <h3 class="qh">5. What is moving it?</h3>
  <p>Policy rate {fmt(last("US.S4.EFFR")?.[1], 2)}%. Tiles: growth and slack {((board && board.tiles) || []).find((t) => t.id === "growth_slack")?.label || "n/a"}, inflation {((board && board.tiles) || []).find((t) => t.id === "inflation")?.label || "n/a"}, external {((board && board.tiles) || []).find((t) => t.id === "external")?.label || "n/a"}, market pricing {((board && board.tiles) || []).find((t) => t.id === "market_pricing")?.label || "n/a"}. The links are on the Edges view: the identities are arithmetic; the hypotheses each carry a claim card and are not causal.</p>

  <h3 class="qh">6. How sure are we?</h3>
  <p>
    Data status: <b>{legs.length} of {legs.length + missingLegs.length} legs present</b>, as of {fmtDate(read.as_of)}, data cutoff {fmtDate(read.data_cutoff)}.
    {staleLegs.length
      ? `Stale legs: ${staleLegs.map((l) => `${l.leg} (${l.stale_reason || "outside its expected release window"})`).join("; ")}.`
      : "No leg is stale under its publication lag, release interval and grace (D-048)."}
    {provisionalLegs.length ? `Provisional prints: ${provisionalLegs.map((l) => l.leg).join(", ")}.` : "No leg carries a provisional print."}
    {closedLegs.length ? `Closed series: ${closedLegs.map((l) => `${l.leg} (ends ${fmtDate(l.latest_date)}, not late)`).join("; ")}.` : ""}
    Missing legs: {missingLegs.map((m) => m.leg).join(", ") || "none"}.
    TIC holdings use the live SLT/BL-2 basis from 2020-01 onward; the older MFH basis before 2020 is a separate closed series with a break marker and is never joined. Fed H.4.1, H.10 and DOL primary routes run in parallel with the FRED convenience reads until one clean week of agreement; default redistribution is denied while parallel.
  </p>
  <p>
    Yields are market prices and are not revised. Term premium and risk-neutral yields are ACM model estimates and move with the model. Breakevens are market prices, not forecasts. The forwards here are computed from par yields treated as zero-coupon: an approximation. TIPS real yields carry a liquidity premium. Auction results are shown in three groups, nominal, inflation-protected and floating, because their high yields are not comparable; high yield is as published and is not used in any score.
  </p>
  <p>
    How it scored: the sample has {bench.sample?.months} months. The label repeats last month's label in {fmt((bench.persistence_share || 0) * 100, 1)}% of months; most frequent label {bench.modal_label} ({fmt((bench.modal_share || 0) * 100, 1)}%). After a label change the 10y moved the same way three months later in
    {bench.hit_rate?.rate === null || bench.hit_rate?.rate === undefined ? "n/a" : fmt(bench.hit_rate.rate * 100, 1) + "%"}
    of cases (n = {bench.hit_rate?.n ?? "n/a"}, {bench.n_flips ?? 0} flips, {bench.n_flat ?? 0} flat). Chance rate on the feature's own history with monthly changes shuffled {bench.chance_runs || 1000} times: <b>{chanceText}</b>. {bench.chance_caption || "Describes how labels behaved. It is not a forecast score."}
    Reported as they are, not tuned. Rule {rule.id} version {rule.version}. Trial {bench.trial_id}. Hash <span class="kv">{String(rule.sha256 || "").slice(0, 16)}</span>. {bench.vintage_policy}
  </p>

  <h3 class="qh">7. What is priced in?</h3>
  <p>Forwards: 1y1y <b>{fmt(dims.priced_path?.fwd_1y1y, 2)}%</b>, 2y1y {fmt(dims.priced_path?.fwd_2y1y, 2)}%, 5y5y {fmt(dims.priced_path?.fwd_5y5y, 2)}%. Risk-neutral 10y <b>{fmt(last("US.S6.RN_10Y")?.[1], 2)}%</b>. 2y minus EFFR {bp(dims.priced_path?.two_year_minus_effr_bp)} ({pricedNote(dims.priced_path?.label)}). 5y5y forward breakeven {fmt(f.be_5y5y, 2)}%. These are break-evens, market pricing, not forecasts.</p>

  <h3 class="qh">8. What would change this read?</h3>
  <p>Pre-registered flags, frozen in rule version {rule.version} before scoring. Active now: <b>{activeFlags.length ? activeFlags.map((x) => x.text).join("; ") : "none"}</b>.</p>
  <ul class="flaglist">
    {#each flags as x (x.id)}
      <li class={x.active ? "on" : ""}><span class="flagdot"></span>{x.text} <span class="small">(now {signed(x.value, 1)} {x.unit})</span> <span class="fcode">{x.id}</span></li>
    {/each}
  </ul>
  <p class="small">Expected next releases: {legs.filter((l) => l.next_release_expected).slice(0, 4).map((l) => `${l.leg} ${fmtDate(l.next_release_expected)}`).join(" · ") || "no scheduled release dates in the registry"}.{expectedNotes.length ? " " + expectedNotes.slice(0, 3).join(" ") : ""}</p>
</section>

<div class="panel" bind:this={legTableEl}>
  <div class="panel-head">
    <h4>Every leg and provenance</h4>
    <span class="small">{legs.length} present or derived &middot; {missingLegs.length} gaps</span>
  </div>
  <div class="table-wrap">
    <table class="data legs">
      <thead>
        <tr><th>Part</th><th>Leg</th><th class="r">Latest</th><th>As of</th><th>Status</th><th>Provenance and source</th></tr>
      </thead>
      <tbody>
        {#each parts as part (part)}
          {#each legs.filter((l) => l.part === part) as l (l.series_id)}
            <tr>
              <td>{l.part}</td>
              <td>{l.leg}</td>
              <td class="r">{l.latest_value === null || l.latest_value === undefined ? "n/a" : fmtVal(l.series_id, l.latest_value)}</td>
              <td>{l.latest_date ? fmtDate(l.latest_date) : "n/a"}</td>
              <td>
                <span class="chip {l.status}">{l.status}</span>
                {#if l.closed_series}<span class="vbadge prov" title={l.closed_note || ""}>closed series</span>{/if}
                {#if l.stale}<span class="vbadge stale" title={l.stale_reason || ""}>stale</span>{/if}
                {#if l.provisional}<span class="vbadge prov">provisional</span>{/if}
                {#if l.break_marker}<span class="vbadge prov" title={l.break_marker}>break</span>{/if}
              </td>
              <td>
                {#if l.source_url}
                  <a href={l.source_url} target="_blank" rel="noopener">{l.source}</a>
                {:else}
                  {l.source}
                {/if}
                {#if l.source_series_id}<span class="small" title={l.source_series_id}> (source key)</span>{/if}
                {#if l.parents && l.parents.length}
                  <div class="prov-chain">
                    derived from
                    {#each l.parents as p, i (p.series_id)}
                      {#if i > 0} · {/if}
                      <button class="plink" onclick={() => selectLeg(p.series_id)}>{p.leg}</button>
                      {#if p.source_url}<a href={p.source_url} target="_blank" rel="noopener">{p.source}</a>{:else}<span>{p.source}</span>{/if}
                    {/each}
                  </div>
                {/if}
              </td>
            </tr>
          {/each}
        {/each}
        {#each missingLegs as m (m.leg)}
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
</div>

<div class="panel">
  <div class="panel-head">
    <h4>Treasury auctions</h4>
    <span class="small">latest {shownAuctions.length} of {auctions.length} stored results</span>
  </div>
  <div class="legbar" style="margin-bottom:8px">
    {#each ["Nominal", "Inflation-protected", "Floating"] as g}
      <button type="button" class="lchip" style={auctionGroup === g ? "border-color:var(--ink);background:#eef2f6" : ""}
              onclick={() => (auctionGroup = g)}>
        {g} ({auctions.filter((a) => (a.auction_group || "Nominal") === g).length})
      </button>
    {/each}
  </div>
  {#if activeGroup}
    <p class="small" style="margin:0 0 8px">
      {activeGroup.group}: {activeGroup.count} auctions. Mean high yield
      {activeGroup.high_yield_mean === null ? "n/a" : fmt(activeGroup.high_yield_mean, 3) + "%"},
      mean bid-to-cover {activeGroup.bid_to_cover_mean === null ? "n/a" : fmt(activeGroup.bid_to_cover_mean, 2)}.
      Averages stay inside this group.
    </p>
  {/if}
  <div class="table-wrap" style="max-height:440px">
    <table class="data">
      <thead>
        <tr>
          <th>Auction</th><th>Security</th><th class="r">{@html annotate("Bid-to-cover ratio")}</th>
          <th class="r">{@html annotate("Dealer share")}</th><th class="r">Indirect share</th>
          <th class="r">{@html annotate("High yield")}</th><th class="r">Offering, $bn</th>
        </tr>
      </thead>
      <tbody>
        {#each shownAuctions as a}
          <tr>
            <td>{fmtDate(a.auction_date)}</td>
            <td>{a.security_term} {a.security_type}{a.reopening === "Yes" ? " (reopening)" : ""}
              {#if a.auction_group && a.auction_group !== "Nominal"}<span class="vbadge prov">{a.auction_group}</span>{/if}
            </td>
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
  <p class="small" style="margin:8px 0 0">
    Nominal, inflation-protected and floating issues are shown in separate groups. High yield is as
    published and is not used in any score. Source: Treasury FiscalData auctions query.
  </p>
</div>
