// The 40 pages and five redirects from 02_PAGE_MAP.md. One place to look up an address.

export const PLACES = [
  { id: "us", label: "United States", path: "us", home: "#/us", short: "United States" },
  { id: "cn", label: "China", path: "cn", home: "#/cn", short: "China" },
  { id: "ng", label: "Nigeria", path: "ng", home: "#/ng", short: "Nigeria" },
  { id: "global", label: "Commodities and crypto", path: "global", home: "#/global", short: "Commodities and crypto" },
];

export const NAV = [
  { key: "board", label: "Board", path: "" },
  { key: "us", label: "United States", path: "us" },
  { key: "cn", label: "China", path: "cn" },
  { key: "ng", label: "Nigeria", path: "ng" },
  { key: "global", label: "Commodities and crypto", path: "global" },
];

export const REFERENCE = [
  { key: "method", path: "method", title: "How the desk works", label: "How the desk works" },
  { key: "rules", path: "rules", title: "Rules and their record", label: "Rules and their record" },
  { key: "links", path: "links", title: "Links between things", label: "Links between things" },
  { key: "calendar", path: "calendar", title: "What is due and what came out", label: "What is due and what came out" },
  { key: "sources", path: "sources", title: "Sources and gaps", label: "Sources and gaps" },
  { key: "glossary", path: "glossary", title: "Words", label: "Words" },
  { key: "export", path: "export", title: "Take the data", label: "Take the data" },
  { key: "fork", path: "fork", title: "Make your own", label: "Make your own" },
];

// The 27 object pages in page order (02_PAGE_MAP section 4).
export const OBJECTS = [
  { path: "us/rates", id: "US.OBJ.RATES", placeId: "us", title: "US rate complex" },
  { path: "us/growth", id: "US.OBJ.GROWTH", placeId: "us", title: "US growth and slack" },
  { path: "us/inflation", id: "US.OBJ.INFLATION", placeId: "us", title: "US inflation" },
  { path: "us/policy", id: "US.OBJ.POLICY", placeId: "us", title: "US policy and liquidity" },
  { path: "us/balance-sheet", id: "US.OBJ.BALANCE_SHEET", placeId: "us", title: "US balance sheet" },
  { path: "us/external", id: "US.OBJ.EXTERNAL", placeId: "us", title: "US external and the dollar" },
  { path: "us/equity-backdrop", id: "US.OBJ.EQUITY_ENV", placeId: "us", title: "US equity backdrop" },
  { path: "cn/growth", id: "CN.OBJ.GROWTH", placeId: "cn", title: "China growth" },
  { path: "cn/prices", id: "CN.OBJ.PRICES", placeId: "cn", title: "China prices" },
  { path: "cn/credit", id: "CN.OBJ.CREDIT", placeId: "cn", title: "China credit" },
  { path: "cn/policy", id: "CN.OBJ.POLICY", placeId: "cn", title: "China policy" },
  { path: "cn/external", id: "CN.OBJ.EXTERNAL", placeId: "cn", title: "China external" },
  { path: "cn/property", id: "CN.OBJ.PROPERTY", placeId: "cn", title: "China property" },
  { path: "cn/market", id: "CN.OBJ.MARKET", placeId: "cn", title: "China market" },
  { path: "cn/cross-check", id: "CN.OBJ.CROSSCHECK", placeId: "cn", title: "China cross-check" },
  { path: "ng/growth", id: "NG.OBJ.GROWTH", placeId: "ng", title: "Nigeria growth" },
  { path: "ng/prices", id: "NG.OBJ.PRICES", placeId: "ng", title: "Nigeria prices" },
  { path: "ng/policy", id: "NG.OBJ.POLICY", placeId: "ng", title: "Nigeria policy" },
  { path: "ng/external", id: "NG.OBJ.EXTERNAL", placeId: "ng", title: "Nigeria external" },
  { path: "ng/fiscal", id: "NG.OBJ.FISCAL", placeId: "ng", title: "Nigeria fiscal" },
  { path: "ng/market", id: "NG.OBJ.MARKET", placeId: "ng", title: "Nigeria market" },
  { path: "ng/breaks", id: "NG.OBJ.BREAKS", placeId: "ng", title: "Nigeria breaks" },
  { path: "ng/equity-backdrop", id: "NG.OBJ.EQUITY_ENV", placeId: "ng", title: "Nigeria equity backdrop" },
  { path: "global/oil", id: "GL.OBJ.OIL", placeId: "global", title: "Oil" },
  { path: "global/cocoa", id: "GL.OBJ.COCOA", placeId: "global", title: "Cocoa" },
  { path: "global/btc", id: "CR.BTC", placeId: "global", title: "Bitcoin" },
  { path: "global/eth", id: "CR.ETH", placeId: "global", title: "Ether" },
];

export const ROUTES = [
  { path: "", kind: "board", title: "The board", nav: "board" },
  ...PLACES.map((p) => ({ path: p.path, kind: "home", placeId: p.id, title: p.label, nav: p.id })),
  ...OBJECTS.map((o) => ({ ...o, kind: "object", route: "#/" + o.path, nav: o.placeId })),
  ...REFERENCE.map((r) => ({ path: r.path, kind: "reference", ref: r.key, title: r.title, nav: "reference" })),
];

export const REDIRECTS = {
  board: "",
  inflation: "us/inflation",
  rates: "us/rates",
  edges: "links",
  releases: "calendar",
};

const BY_PATH = Object.fromEntries(ROUTES.map((r) => [r.path, r]));

export function routeByPath(path) {
  return BY_PATH[path] || null;
}

export function objectRoute(objectId) {
  const o = OBJECTS.find((x) => x.id === objectId);
  return o ? "#/" + o.path : null;
}

// Resolve a location hash to a page, a redirect, a series record, or "unknown".
export function resolveHash(hash) {
  let raw = String(hash || "").replace(/^#\/?/, "");
  let query = "";
  const qi = raw.indexOf("?");
  if (qi >= 0) {
    query = decodeURIComponent(raw.slice(qi + 1));
    raw = raw.slice(0, qi);
  }
  raw = raw.replace(/\/+$/, "");
  if (raw.startsWith("series/")) {
    return { kind: "series", seriesId: decodeURIComponent(raw.slice("series/".length)), query };
  }
  if (Object.prototype.hasOwnProperty.call(REDIRECTS, raw)) {
    const target = REDIRECTS[raw];
    return { kind: "redirect", from: raw, to: "#/" + target, path: target };
  }
  const route = BY_PATH[raw];
  if (!route) return { kind: "unknown", path: raw, query };
  return { ...route, path: raw, query };
}

export function placeById(id) {
  return PLACES.find((p) => p.id === id) || null;
}

export function referenceByKey(key) {
  return REFERENCE.find((r) => r.key === key) || null;
}

// Previous and next object in the same place, in page order.
export function neighbours(objectId) {
  const idx = OBJECTS.findIndex((o) => o.id === objectId);
  if (idx < 0) return { prev: null, next: null };
  const cur = OBJECTS[idx];
  const same = OBJECTS.filter((o) => o.placeId === cur.placeId);
  const i = same.findIndex((o) => o.id === objectId);
  return {
    prev: i > 0 ? same[i - 1] : null,
    next: i >= 0 && i < same.length - 1 ? same[i + 1] : null,
  };
}

// Path line parts: Board / United States / US inflation. Each part is a link.
export function breadcrumb(route) {
  if (!route || route.kind === "board") return [{ label: "Board", href: "#/" }];
  if (route.kind === "home") {
    const p = placeById(route.placeId);
    return [{ label: "Board", href: "#/" }, { label: p ? p.label : route.title, href: null }];
  }
  if (route.kind === "object") {
    const p = placeById(route.placeId);
    return [
      { label: "Board", href: "#/" },
      { label: p ? p.label : "", href: p ? p.home : "#/" },
      { label: route.title, href: null },
    ];
  }
  if (route.kind === "reference") {
    return [{ label: "Board", href: "#/" }, { label: "Reference", href: null }, { label: route.title, href: null }];
  }
  return [{ label: "Board", href: "#/" }];
}
