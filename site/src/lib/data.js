// Per-route data loading. Each page loads only what it shows, so the first load stays small.

async function get(path) {
  const r = await fetch(`./data/${path}`, { cache: "no-store" });
  if (!r.ok) throw new Error(`${path} returned ${r.status}`);
  return r.json();
}

export async function loadBoard() {
  const [board, library] = await Promise.all([get("board.json"), get("library.json")]);
  return { board, library };
}

export async function loadIndex() {
  const index = await get("objects/index.json");
  return { index: index.objects || [] };
}

export async function loadObject(id) {
  return get(`objects/${id}.json`);
}

export async function loadObjectDetail(id) {
  return get(`objects/${id}.detail.json`);
}

export async function loadGlossary() {
  return { glossary: await get("glossary.json") };
}

export async function loadHome() {
  const [board, index, library] = await Promise.all([
    get("board.json"), get("objects/index.json"), get("library.json"),
  ]);
  return { board, index: index.objects || [], library };
}

export async function loadNotBuilt() {
  const index = await get("objects/index.json");
  return { index: index.objects || [] };
}

export async function loadLive() {
  return get("objects/live.json");
}

export async function loadLibrary() {
  return get("library.json");
}

// Step 8c: heavy engine figures (weekly curves and parts) load only when a tab needs them.
const ENGINE_DATA = { "US.OBJ.RATES": "engines/rates.json" };

export function hasEngineData(id) {
  return Boolean(ENGINE_DATA[id]);
}

export async function loadEngines(id) {
  const path = ENGINE_DATA[id];
  if (!path) return null;
  return get(path);
}

export async function loadRevisions() {
  return get("revisions.json");
}

export async function loadObjectFirstScreen(id) {
  const [glossary, obj] = await Promise.all([
    get("glossary.json"),
    get(`objects/${id}.json`),
  ]);
  return { glossary, obj };
}

export async function loadRules() {
  const [rules, benchmarks, board, rates] = await Promise.all([
    get("rules.json"), get("benchmarks.json"), get("board.json"), get("rates.json"),
  ]);
  return { rules, benchmarks, board, rates };
}

export async function loadLinks() {
  const [graph, glossary, library] = await Promise.all([
    get("graph.json"), get("glossary.json"), get("library.json"),
  ]);
  return { graph, glossary, library };
}

export async function loadCalendar() {
  const [releases, board] = await Promise.all([get("releases.json"), get("board.json")]);
  return { releases, board };
}

export async function loadSources() {
  return { sources: await get("sources.json") };
}

export async function loadManifest() {
  return { manifest: await get("manifest.json") };
}

export async function loadAll() {
  const names = ["board", "series", "rules", "glossary", "provenance", "releases", "benchmarks", "graph", "rates"];
  const out = {};
  await Promise.all(
    names.map(async (n) => {
      out[n] = await get(`${n}.json`);
    })
  );
  try {
    out.objects = {
      "US.OBJ.RATES": await get("objects/US.OBJ.RATES.json"),
      "US.OBJ.INFLATION": await get("objects/US.OBJ.INFLATION.json"),
    };
  } catch { /* older export without objects */ }
  return out;
}
