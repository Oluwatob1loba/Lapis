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
  return out;
}
