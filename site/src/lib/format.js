// Formatting and reading helpers.

export const SHORT = {
  "US.S1.GDP_REAL": "Real GDP",
  "US.S1.PAYROLLS": "Nonfarm payrolls",
  "US.S1.UNRATE": "Unemployment rate",
  "US.S2.CLAIMS": "Initial claims pct",
  "US.S3.CPI_CORE": "Core CPI",
  "US.S3.PCE_CORE": "Core PCE",
  "US.S4.EFFR": "EFFR",
  "US.S4.FED_ASSETS": "Fed total assets",
  "US.S4.ON_RRP": "ON RRP",
  "US.S4.TGA": "Treasury General Account",
  "US.S4.NET_LIQ": "Net liquidity",
  "US.S5.DOLLAR_BROAD": "Broad dollar",
  "US.S5.DOLLAR_BROAD_CHG3M": "Broad dollar, 3m change",
  "US.S5.DOLLAR_BROAD_PCT": "Broad dollar percentile",
  "US.S6.UST_3M": "3m Treasury",
  "US.S6.UST_2Y": "2y Treasury",
  "US.S6.UST_5Y": "5y Treasury",
  "US.S6.UST_10Y": "10y Treasury",
  "US.S6.UST_30Y": "30y Treasury",
  "US.S6.UST_10Y_REAL": "10y real yield",
  "US.S6.BREAKEVEN_10Y": "10y breakeven",
  "US.S6.TERM_PREM_10Y": "10y term premium",
  "US.S6.UST_6M": "6m Treasury",
  "US.S6.UST_1Y": "1y Treasury",
  "US.S6.UST_3Y": "3y Treasury",
  "US.S6.UST_7Y": "7y Treasury",
  "US.S6.UST_20Y": "20y Treasury",
  "US.S6.UST_5Y_REAL": "5y real yield",
  "US.S6.UST_20Y_REAL": "20y real yield",
  "US.S6.UST_30Y_REAL": "30y real yield",
  "US.S6.TERM_PREM_2Y": "2y term premium",
  "US.S6.TERM_PREM_5Y": "5y term premium",
  "US.S6.RN_2Y": "2y risk-neutral yield",
  "US.S6.RN_5Y": "5y risk-neutral yield",
  "US.S6.RN_10Y": "10y risk-neutral yield",
  "US.S6.BREAKEVEN_5Y": "5y breakeven",
  "US.S6.BREAKEVEN_20Y": "20y breakeven",
  "US.S6.BREAKEVEN_30Y": "30y breakeven",
  "US.S6.BE_5Y5Y": "5y5y forward breakeven",
  "US.S6.FWD_1Y1Y": "1y1y forward",
  "US.S6.FWD_2Y1Y": "2y1y forward",
  "US.S6.FWD_5Y5Y": "5y5y forward",
  "US.S6.SPREAD_2S10S": "2s10s spread",
  "US.S6.SPREAD_3M10Y": "3m10y spread",
  "US.S6.SPREAD_5S30S": "5s30s spread",
  "US.S6.CURV_2S5S10S": "2s5s10s curvature",
};

export function shortName(id, seriesMeta) {
  if (SHORT[id]) return SHORT[id];
  if (seriesMeta && seriesMeta[id]) return seriesMeta[id].title;
  return id;
}

// Stored state records are append-only: External evidence now writes the two derived feature ids,
// older records carry the base id twice. Readers accept either.
export const DOLLAR_IDS = ["US.S5.DOLLAR_BROAD_CHG3M", "US.S5.DOLLAR_BROAD_PCT", "US.S5.DOLLAR_BROAD"];

export function fmt(v, d = 2) {
  if (v === null || v === undefined || Number.isNaN(Number(v))) return "n/a";
  return Number(v).toLocaleString("en-US", { minimumFractionDigits: 0, maximumFractionDigits: d });
}

export function signed(v, d = 1) {
  if (v === null || v === undefined) return "n/a";
  const n = Number(v);
  return (n > 0 ? "+" : "") + n.toFixed(d);
}

const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

export function fmtDate(iso, withYear = true) {
  if (!iso) return "n/a";
  const [y, m, d] = iso.slice(0, 10).split("-").map(Number);
  return `${d} ${MON[m - 1]}${withYear ? " " + y : ""}`;
}

export function fmtDateTime(iso) {
  if (!iso) return "n/a";
  return iso.replace("T", " ").replace("Z", " UTC");
}

const UP = new Set(["expanding", "rising", "tightening", "strengthening", "ample"]);
const DOWN = new Set(["contracting", "easing", "weakening", "falling", "tight"]);
const MID = new Set(["neutral", "sticky", "on hold", "steady", "range-bound", "mid", "insufficient", "stale", "unchanged"]);

export function polarity(label) {
  const l = String(label || "").toLowerCase();
  if (UP.has(l)) return "up";
  if (DOWN.has(l)) return "down";
  if (MID.has(l)) return "mid";
  return "none";
}

export function polClass(label) {
  return "pol-" + polarity(label);
}

export const COLORS = { up: "#2f5d8a", down: "#9c5636", mid: "#6b7280", none: "#9aa1ab" };

export const FEATURE_LABEL = {
  two_quarter_avg_saar: "2-quarter average, SAAR",
  three_month_avg_change_k: "3-month average change",
  three_month_change_pp: "3-month change",
  sahm: "Sahm rule gap",
  percentile_4wk_avg: "4-week average percentile",
  ann3m: "3-month annualized",
  yoy: "Year over year",
  chg3m_pp: "3-month change",
  percentile: "Percentile",
  chg3m_bp: "3-month change",
  chg13w_bn: "13-week change",
  real_policy_gap_pp: "Real policy gap",
  priced_path_2y_minus_effr_bp: "2y minus EFFR",
  chg3m_pct: "3-month change",
  chg63_bp: "63-day change",
  real_chg63_bp: "Real yield change",
  breakeven_chg63_bp: "Breakeven change",
  term_premium_chg63_bp: "Term premium change",
  slope_10y_minus_effr_bp: "10y minus EFFR",
  real_10y_percentile: "Real 10y percentile",
  score_sum: "Score sum",
  hot: "Gauges at or above 2.5%",
  cool: "Gauges at or below 2.0%",
};

export function featureText(key, v) {
  if (v === null || v === undefined) return "n/a";
  if (typeof v === "boolean") return v ? "yes" : "no";
  const n = Number(v);
  if (Number.isNaN(n)) return String(v);
  switch (key) {
    case "two_quarter_avg_saar":
    case "ann3m":
    case "yoy":
      return `${fmt(n, 2)}%`;
    case "three_month_avg_change_k":
      return `${fmt(n, 1)}k`;
    case "three_month_change_pp":
    case "chg3m_pp":
    case "sahm":
    case "real_policy_gap_pp":
      return `${signed(n, 2)} pp`;
    case "percentile":
    case "percentile_4wk_avg":
    case "real_10y_percentile":
      if (n <= 0.1) return "lowest in 10 years";
      if (n >= 99.9) return "highest in 10 years";
      return `${fmt(n, 1)}th percentile of 10 years`;
    case "chg3m_bp":
    case "chg63_bp":
    case "real_chg63_bp":
    case "breakeven_chg63_bp":
    case "term_premium_chg63_bp":
    case "priced_path_2y_minus_effr_bp":
    case "slope_10y_minus_effr_bp":
      return `${signed(n, 1)} bp`;
    case "chg13w_bn":
      return `${signed(n, 1)} bn`;
    case "chg3m_pct":
      return `${signed(n, 2)}%`;
    case "score_sum":
      return signed(n, 0);
    default:
      return fmt(n, 2);
  }
}

export function featureSummary(feat) {
  if (!feat) return "";
  return Object.entries(feat)
    .filter(([k, v]) => v !== null && v !== undefined && typeof v !== "object" && typeof v !== "boolean")
    .map(([k, v]) => `${FEATURE_LABEL[k] || k}: ${featureText(k, v)}`)
    .join("; ");
}

export function inputValue(input, seriesMeta) {
  const meta = seriesMeta[input.series_id] || {};
  const units = meta.units || "";
  const v = input.value;
  if (units === "percentile") {
    const n = Number(v);
    if (n <= 0.1) return "lowest in 10 years";
    if (n >= 99.9) return "highest in 10 years";
    return `${fmt(n, 1)}th percentile of 10 years`;
  }
  if (units === "percent") return `${fmt(v, 2)}%`;
  if (units === "index") return fmt(v, 2);
  if (units === "thousands") return `${fmt(v, 0)}k`;
  if (units === "USD bn") return `${fmt(v, 1)} bn`;
  return fmt(v, 2);
}

export function tileRead(tile, seriesMeta) {
  const ev = tile.evidence || {};
  const f = ev.features || {};
  const parts = [];
  if (ev.stale) return "All inputs are stale. The label is withheld until fresh data arrives.";
  const byId = {};
  for (const i of ev.inputs || []) {
    if (!byId[i.series_id]) byId[i.series_id] = [];
    byId[i.series_id].push(i);
  }
  const get = (sid, key) => {
    for (const s of [].concat(sid)) for (const i of byId[s] || []) if (i.feature && key in i.feature) return i.feature[key];
    return undefined;
  };
  switch (tile.id) {
    case "growth_slack": {
      parts.push(`Score ${signed(f.score_sum, 0)} of 4. ${ev.breadth || ""}.`);
      if (f.sahm !== null && f.sahm !== undefined) parts.push(`Sahm rule gap ${signed(f.sahm, 2)} pp.`);
      break;
    }
    case "inflation": {
      parts.push(`${f.hot ?? 0} of 3 gauges at or above 2.5%, ${f.cool ?? 0} at or below 2.0%. ${ev.breadth || ""}.`);
      break;
    }
    case "policy_liquidity": {
      const bp = get("US.S4.EFFR", "chg3m_bp");
      if (bp !== undefined) parts.push(`EFFR ${signed(bp, 1)} bp over 3 months.`);
      const nl = get("US.S4.NET_LIQ", "chg13w_bn");
      const pct = get("US.S4.NET_LIQ", "percentile");
      if (nl !== undefined) parts.push(`Net liquidity 13-week change ${signed(nl, 1)} bn, ${fmt(pct, 1)}th percentile of 10 years.`);
      break;
    }
    case "external": {
      const c = get(DOLLAR_IDS, "chg3m_pct");
      const p = get(DOLLAR_IDS, "percentile");
      if (c !== undefined) parts.push(`Broad dollar ${signed(c, 2)}% over 3 months.`);
      if (p !== undefined) parts.push(p <= 0.1 ? "Lowest in 10 years." : p >= 99.9 ? "Highest in 10 years." : `Level at the ${fmt(p, 1)}th percentile of 10 years.`);
      break;
    }
    case "market_pricing": {
      const y10 = (byId["US.S6.UST_10Y"] || [])[0];
      const chg = get("US.S6.UST_10Y", "chg63_bp");
      if (y10) parts.push(`10y at ${fmt(y10.value, 2)}%, ${signed(chg, 1)} bp over 63 trading days.`);
      if (tile.sublabel) parts.push(`Driver: ${tile.sublabel}.`);
      const rg = (f.curve_regimes || []).find((r) => r.pair === "3m10s");
      if (rg) parts.push(`3m10s: ${rg.label.replace("3m10s ", "")}.`);
      break;
    }
  }
  return parts.join(" ");
}

export function tileFigure(tile) {
  const ev = tile.evidence || {};
  const f = ev.features || {};
  const inputs = ev.inputs || [];
  const feat = (sid, key) => {
    for (const s of [].concat(sid)) for (const i of inputs) if (i.series_id === s && i.feature && key in i.feature) return i.feature[key];
    return undefined;
  };
  const val = (sid) => {
    for (const i of inputs) if (i.series_id === sid) return i.value;
    return undefined;
  };
  switch (tile.id) {
    case "growth_slack":
      return {
        figure: `Score ${signed(f.score_sum, 0)} of 4`,
        note: `${ev.breadth || ""}${f.sahm !== undefined ? `; Sahm gap ${signed(f.sahm, 2)} pp` : ""}`,
      };
    case "inflation": {
      const ann3 = feat("US.S3.CPI_CORE", "ann3m");
      const be = val("US.S6.BREAKEVEN_10Y");
      return {
        figure: ann3 !== undefined ? `Core CPI ${fmt(ann3, 2)}% 3m ann.` : "Core CPI missing",
        note: be !== undefined ? `10y breakeven ${fmt(be, 2)}%` : "Breakeven missing",
      };
    }
    case "policy_liquidity": {
      const bp = feat("US.S4.EFFR", "chg3m_bp");
      const pct = feat("US.S4.NET_LIQ", "percentile");
      return {
        figure: bp !== undefined ? `EFFR ${signed(bp, 1)} bp in 3m` : "EFFR missing",
        note: pct !== undefined ? `Net liquidity ${fmt(pct, 1)}th percentile of 10 years for the 13-week change` : "Net liquidity missing",
      };
    }
    case "external": {
      const c = feat(DOLLAR_IDS, "chg3m_pct");
      const p = feat(DOLLAR_IDS, "percentile");
      return {
        figure: c !== undefined ? `Broad dollar ${signed(c, 2)}% in 3m` : "Dollar missing",
        note: p === undefined ? "" : p <= 0.1 ? "lowest in 10 years" : p >= 99.9 ? "highest in 10 years" : `${fmt(p, 1)}th percentile of 10 years`,
      };
    }
    case "market_pricing": {
      const y10 = val("US.S6.UST_10Y");
      const chg = feat("US.S6.UST_10Y", "chg63_bp");
      const rg = (f.curve_regimes || []).find((r) => r.pair === "3m10s");
      return {
        figure: y10 !== undefined ? `10y ${fmt(y10, 2)}%, ${signed(chg, 1)} bp in 63d` : "10y missing",
        note: rg ? `3m10s ${rg.label.replace("3m10s ", "")}` : "",
      };
    }
  }
  return { figure: "", note: "" };
}

export const LABEL_ORDER = {
  growth_slack: ["Expanding", "Neutral", "Contracting", "stale"],
  inflation: ["Rising", "Sticky", "Easing", "stale"],
  policy_liquidity: ["Tightening", "On hold", "Easing", "stale"],
  external: ["Strengthening", "Steady", "Weakening", "stale"],
  market_pricing: ["Rising", "Range-bound", "Falling", "stale"],
};

export const TILE_SHORT = {
  growth_slack: "Growth and slack",
  inflation: "Inflation",
  policy_liquidity: "Policy and liquidity",
  external: "External",
  market_pricing: "Market pricing",
};

export const LAYER_NAMES = {
  rates_and_curve: "Rates and the curve",
  liquidity_and_policy: "Liquidity and policy",
  growth_and_inflation: "Growth and inflation",
  external_and_fx: "External and FX",
  statistics: "Statistics",
  tile_labels: "Tile labels",
};
