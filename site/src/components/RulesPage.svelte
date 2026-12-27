<script>
  // Rules and their record: every rule's text, version, hash and how its labels behaved.
  let { rules, benchmarks, board, rates } = $props();

  let list = $derived(rules?.rules || []);
  let tiles = $derived(board?.tiles || []);
  let tileByRule = $derived(Object.fromEntries(tiles.map((t) => [t.rule_id, t])));
  let benchByRule = $derived.by(() => {
    const out = { ...(benchmarks?.rules || {}) };
    if (rates?.benchmark) out["US.R1.RATES"] = rates.benchmark;
    return out;
  });
  let rows = $derived(list.map((r) => ({ ...r, bench: benchByRule[r.id] || null })));

  let labelNow = (r) => {
    if (r.id === "US.R1.RATES") return rates?.read?.label || "n/a";
    return tileByRule[r.id]?.label || "n/a";
  };
  let pct = (v) => (v === null || v === undefined ? "n/a" : (Number(v) * 100).toFixed(1) + "%");
  let months = (b) => (b && b.sample && b.sample.months !== undefined ? b.sample.months : "n/a");
  let hitRate = (b) => (b && b.hit_rate ? pct(b.hit_rate.rate) : "n/a");
  let hitN = (b) => (b && b.hit_rate && b.hit_rate.n !== undefined ? b.hit_rate.n : "n/a");
</script>

<div class="ref-page">
  <p class="small">Reference</p>
  <h1>Rules and their record</h1>
  <p class="lede">
    Every rule, its version, its hash, and how its labels behaved. A rule is written before its first label and its hash
    is frozen. The rule text is shown as a document, in quotes. Hit rate is the share of label changes after which the
    reference series moved the same way three months later. Chance is what a shuffled version of the same input gives. It
    describes how labels behaved. It is not a forecast score.
  </p>

  <div class="table-wrap">
    <table class="data rules-table">
      <thead>
        <tr>
          <th scope="col">Rule</th>
          <th scope="col">Version</th>
          <th scope="col">Labels now</th>
          <th scope="col" class="num">Months tested</th>
          <th scope="col" class="num">Repeat share</th>
          <th scope="col" class="num">Hit rate (n)</th>
          <th scope="col" class="num">Chance</th>
        </tr>
      </thead>
      <tbody>
        {#each rows as r (r.id)}
          <tr>
            <td><b>{r.title}</b><div class="small mono">{r.id}</div></td>
            <td>{r.version}<div class="small mono">{String(r.sha256 || "").slice(0, 12)}</div></td>
            <td>{labelNow(r)}</td>
            <td class="num">{months(r.bench)}</td>
            <td class="num">{r.bench ? pct(r.bench.persistence_share) : "n/a"}</td>
            <td class="num">{hitRate(r.bench)} ({hitN(r.bench)})</td>
            <td class="num">{r.bench ? pct(r.bench.chance_rate) : "n/a"}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>

  <h2>Rule texts</h2>
  {#each list as r (r.id)}
    <article class="rule-doc">
      <h3>{r.title} <small>{r.id} version {r.version}</small></h3>
      <blockquote>{r.text}</blockquote>
      <div class="small mono">sha256 {r.sha256}</div>
    </article>
  {/each}
</div>

<style>
  .ref-page h2 { margin: 18px 0 6px; font-size: 17px; font-weight: 600; }
  .mono { font-family: var(--mono); overflow-wrap: anywhere; }
  .rules-table td { vertical-align: top; }
  .rule-doc { border: 1px solid var(--line); border-radius: 3px; padding: 10px 12px; margin: 8px 0; background: var(--bg2); }
  .rule-doc h3 { margin: 0 0 4px; font-size: 15px; }
  .rule-doc h3 small { font-weight: 400; color: var(--ink2); font-size: 12px; margin-left: 6px; }
  .rule-doc blockquote { margin: 4px 0 6px; padding-left: 12px; border-left: 2px solid var(--line); font-size: 13px; color: var(--ink); }
</style>
