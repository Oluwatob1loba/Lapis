export async function loadAll() {
  const names = ["board", "series", "rules", "glossary", "provenance", "releases", "benchmarks", "graph", "rates"];
  const out = {};
  await Promise.all(
    names.map(async (n) => {
      const r = await fetch(`./data/${n}.json`, { cache: "no-store" });
      if (!r.ok) throw new Error(`${n}.json returned ${r.status}`);
      out[n] = await r.json();
    })
  );
  if (out.objects) return out;
  try {
    const r = await fetch("./data/objects/US.OBJ.RATES.json", { cache: "no-store" });
    if (r.ok) out.objects = { "US.OBJ.RATES": await r.json() };
  } catch { /* older export without objects */ }
  return out;
}

export async function loadObject(id) {
  const r = await fetch(`./data/objects/${id}.json`, { cache: "no-store" });
  if (!r.ok) throw new Error(`${id}.json returned ${r.status}`);
  return r.json();
}

export async function loadFirstScreen() {
  const names = ["board", "glossary", "objects/US.OBJ.RATES"];
  const out = {};
  await Promise.all(
    names.map(async (n) => {
      const r = await fetch(`./data/${n}.json`, { cache: "no-store" });
      if (!r.ok) throw new Error(`${n}.json returned ${r.status}`);
      if (n.includes("/")) {
        out.objects = { "US.OBJ.RATES": await r.json() };
      } else {
        out[n] = await r.json();
      }
    })
  );
  return out;
}
