// What is special to each place, and the links between that place's objects (02_PAGE_MAP, 03_EXPERIENCE_SPEC 3.4).

export const PLACE_INTRO = {
  us: "Seven objects cover the United States: the rate complex, growth and slack, inflation, policy and liquidity, balance sheet, external, and the equity backdrop. Each page answers the same seven questions and opens the evidence under them.",
  cn: "Eight objects cover China. Official figures are put beside independent and physical measures on the cross-check page. The official series are smoothed, so several pages show where the measures part.",
  ng: "Eight objects cover Nigeria. Oil is the framing line: it reaches growth, prices, fiscal and external. The breaks page lists the dates when a Nigerian number changed its meaning, and no change is measured across them.",
  global: "Four objects have no country: oil, cocoa, Bitcoin and Ether. These are priced in US dollars. See the dollar.",
};

export const PLACE_LINKS = {
  us: [
    ["US.OBJ.RATES", "US.OBJ.POLICY", "hypothesis"],
    ["US.OBJ.RATES", "US.OBJ.INFLATION", "hypothesis"],
    ["US.OBJ.RATES", "US.OBJ.BALANCE_SHEET", "hypothesis"],
    ["US.OBJ.RATES", "US.OBJ.EXTERNAL", "association"],
    ["US.OBJ.GROWTH", "US.OBJ.POLICY", "hypothesis"],
    ["US.OBJ.GROWTH", "US.OBJ.INFLATION", "hypothesis"],
    ["US.OBJ.GROWTH", "US.OBJ.RATES", "association"],
    ["US.OBJ.INFLATION", "US.OBJ.POLICY", "hypothesis"],
    ["US.OBJ.POLICY", "US.OBJ.BALANCE_SHEET", "identity"],
    ["US.OBJ.EQUITY_ENV", "US.OBJ.GROWTH", "parent"],
    ["US.OBJ.EQUITY_ENV", "US.OBJ.INFLATION", "parent"],
    ["US.OBJ.EQUITY_ENV", "US.OBJ.POLICY", "parent"],
    ["US.OBJ.EQUITY_ENV", "US.OBJ.RATES", "parent"],
    ["US.OBJ.EQUITY_ENV", "US.OBJ.EXTERNAL", "parent"],
  ],
  cn: [
    ["CN.OBJ.GROWTH", "CN.OBJ.CREDIT", "association"],
    ["CN.OBJ.GROWTH", "CN.OBJ.PROPERTY", "hypothesis"],
    ["CN.OBJ.GROWTH", "CN.OBJ.CROSSCHECK", "cross-check"],
    ["CN.OBJ.GROWTH", "CN.OBJ.PRICES", "association"],
    ["CN.OBJ.CREDIT", "CN.OBJ.PROPERTY", "hypothesis"],
    ["CN.OBJ.CREDIT", "CN.OBJ.POLICY", "hypothesis"],
    ["CN.OBJ.POLICY", "CN.OBJ.MARKET", "hypothesis"],
    ["CN.OBJ.POLICY", "CN.OBJ.EXTERNAL", "hypothesis"],
    ["CN.OBJ.PRICES", "CN.OBJ.POLICY", "hypothesis"],
  ],
  ng: [
    ["NG.OBJ.GROWTH", "NG.OBJ.FISCAL", "association"],
    ["NG.OBJ.GROWTH", "NG.OBJ.PRICES", "association"],
    ["NG.OBJ.PRICES", "NG.OBJ.POLICY", "hypothesis"],
    ["NG.OBJ.PRICES", "NG.OBJ.EXTERNAL", "association"],
    ["NG.OBJ.POLICY", "NG.OBJ.MARKET", "hypothesis"],
    ["NG.OBJ.POLICY", "NG.OBJ.EXTERNAL", "hypothesis"],
    ["NG.OBJ.EXTERNAL", "NG.OBJ.FISCAL", "association"],
    ["NG.OBJ.FISCAL", "NG.OBJ.MARKET", "association"],
    ["NG.OBJ.EQUITY_ENV", "NG.OBJ.GROWTH", "parent"],
    ["NG.OBJ.EQUITY_ENV", "NG.OBJ.PRICES", "parent"],
    ["NG.OBJ.EQUITY_ENV", "NG.OBJ.POLICY", "parent"],
    ["NG.OBJ.EQUITY_ENV", "NG.OBJ.EXTERNAL", "parent"],
    ["NG.OBJ.EQUITY_ENV", "NG.OBJ.MARKET", "parent"],
  ],
  global: [],
};

export const PLACE_LINK_NOTES = {
  us: "",
  cn: "The cross-check page compares every China object with an independent or physical measure.",
  ng: "The breaks page marks dates that cut every Nigeria series. No change is measured across them.",
  global: "Oil links to US inflation and to Nigeria external and fiscal. Cocoa links to US external and Nigeria external. Bitcoin and Ether link to US rates, US external and the US balance sheet.",
};

export const LINK_KIND_LABEL = {
  identity: "identity",
  hypothesis: "hypothesis",
  association: "association",
  "cross-check": "cross-check",
  parent: "parent page",
};
