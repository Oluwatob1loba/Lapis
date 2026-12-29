<script>
  // Shared Rules engine: frozen rule text, word cut-offs with sliders, flags, record and certainty.
  import VectorStrip from "../object/VectorStrip.svelte";
  import { fmt, signed } from "../../lib/format.js";

  let { obj, data = null } = $props();
  let rule = $derived(obj.rule || {});
  let bench = $derived(obj.benchmark || {});
  let flags = $derived(obj.read_change?.flags || []);
  let activeCount = $derived(flags.filter((f) => f.active).length);
  let sliders = $derived(data?.rules || []);

  let vals = $state({});
  let inited = $state(false);
  $effect(() => {
    if (!inited && data?.rules?.length) {
      const o = {};
      for (const r of data.rules) o[r.key] = r.value ?? r.min;
      vals = o;
      inited = true;
    }
  });

  function current(r) {
    const v = vals[r.key];
    return v === undefined || v === null ? (r.value ?? r.min) : v;
  }
  function wordFor(r, v) {
    const [lo, hi] = r.cuts;
    const low = r.lower_strict ? v < lo : v <= lo;
    if (low) return r.words[0];
    if (v >= hi) return r.words[2];
    return r.words[1];
  }
  function reset() {
    const o = {};
    for (const r of sliders) o[r.key] = r.value ?? r.min;
    vals = o;
  }
  let ruleRows = $derived(sliders.map((r) => {
    const v = current(r);
    return { r, v, w: wordFor(r, v) };
  }));
  let hit = $derived(bench.hit_rate || {});
  let hitText = $derived(hit.rate === null || hit.rate === undefined ? "n/a" : `${(hit.rate * 100).toFixed(1)}%`);
  let chanceText = $derived(
    bench.chance_rate === null || bench.chance_rate === undefined ? "n/a" :
    `${(bench.chance_rate * 100).toFixed(1)}% (5th to 95th percentile ${(bench.chance_p05 * 100).toFixed(1)} to ${(bench.chance_p95 * 100).toFixed(1)}%)`
  );
  let persText = $derived(bench.persistence_share === null || bench.persistence_share === undefined ? "n/a" : `${(bench.persistence_share * 100).toFixed(1)}%`);
  let sha = $derived(String(rule.sha256 || "").slice(0, 16));
</script>

<div class="rules-grid">
  <div>
    {#if sliders.length}
      <div class="rule-head">
        <h3>Where each word flips</h3>
        <button type="button" class="pill" onclick={reset}>Back to today</button>
      </div>
      <div class="rule-list">
        {#each ruleRows as { r, v, w } (r.key)}
          <div class="rule">
            <label for={"r-" + r.key}>{r.label}</label>
            <div class="slider">
              <input type="range" id={"r-" + r.key} min={r.min} max={r.max} step={r.step}
                     value={v} oninput={(e) => (vals = { ...vals, [r.key]: Number(e.target.value) })}
                     aria-label={r.label} />
              <div class="ticks">
                {#each r.cuts as c (c)}
                  <span style="left:{((c - r.min) / (r.max - r.min)) * 100}%">| {fmt(c, 0)}</span>
                {/each}
              </div>
            </div>
            <div class="w">
              <span class={v !== r.value ? "word changed" : "word"}>{w}</span>
              <small>{r.kind === "percentile" ? `${fmt(v, 1)} of 100` : `${signed(v, 0)} bp`}</small>
            </div>
            <p class="cut">{r.rule}</p>
          </div>
        {/each}
      </div>
    {:else}
      <p class="small">This page's rule has no slider here yet. Its frozen text is below.</p>
    {/if}

    <h3 class="sub">The words on this page</h3>
    <VectorStrip dimensions={obj.dimensions || []} />
  </div>

  <div>
    <h3>{obj.read_change?.title || "What would change this read"}</h3>
    <p class="small">{activeCount} of {flags.length} on now.</p>
    <ul class="flaglist">
      {#each flags as x (x.id)}
        <li class={x.active ? "on" : ""}>
          <span class="flagdot" aria-hidden="true"></span>
          <span>{x.text}</span>
          <span class="small">now {signed(x.value, 1)} {x.unit}</span>
          <span class="mono">{x.id}</span>
        </li>
      {/each}
    </ul>
    {#if obj.read_change?.footer}<p class="small">{obj.read_change.footer}</p>{/if}

    <h3 class="sub">Frozen rule</h3>
    <blockquote class="frozen" data-frozen-rule>"{rule.text || ""}"</blockquote>
    <p class="small">
      Rule <span class="mono">{rule.id}</span> version {rule.version || "1.0"}, locked.
      Fingerprint <span class="mono">{sha}</span>. Trial <span class="mono">{bench.trial_id || obj.trial_id}</span>.
    </p>
    {#if bench.vintage_policy}<p class="small">{bench.vintage_policy}</p>{/if}

    <h3 class="sub">Did the word predict anything?</h3>
    <p>
      {bench.sample?.months ?? "n/a"} months. Repeats last label {persText} of months.
      After a label change, hit rate {hitText} (n = {hit.n ?? "n/a"}), chance {chanceText}.
      {bench.chance_caption || "Describes how labels behaved. It is not a forecast score."}
    </p>

    <h3 class="sub">How sure</h3>
    <dl class="cert">
      {#each obj.certainty || [] as line (line.label)}
        <dt>{line.label.replaceAll("_", " ")}</dt>
        <dd>{line.text}</dd>
      {/each}
    </dl>
  </div>
</div>

<style>
  .rules-grid { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); gap: 28px; align-items: start; }
  h3 { font-size: 16px; font-weight: 600; margin: 0 0 8px; }
  h3.sub { margin-top: 20px; }
  .rule-head { display: flex; align-items: baseline; justify-content: space-between; gap: 10px; }
  .pill {
    border: 1px solid #b9cfda; background: #fff; color: var(--ink); border-radius: 20px;
    padding: 6px 11px; font-size: 14px; cursor: pointer; min-height: 34px;
  }
  .pill:hover { border-color: var(--blue); }
  .rule-list { display: grid; gap: 14px; margin-top: 6px; }
  .rule { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 3px 12px; align-items: baseline; }
  .rule label { font-size: 15px; font-weight: 500; }
  .rule .slider { grid-column: 1 / -1; position: relative; padding-bottom: 14px; }
  .rule input { width: 100%; accent-color: #1149da; min-height: 24px; }
  .ticks { position: absolute; left: 0; right: 0; bottom: -2px; height: 14px; font-size: 13px; color: var(--soft); }
  .ticks span { position: absolute; transform: translateX(-2px); white-space: nowrap; }
  .rule .w { text-align: right; }
  .rule .word { font-size: 17px; font-weight: 600; display: block; }
  .rule .word.changed { color: var(--blue); }
  .rule .w small { font-size: 13px; color: var(--soft); font-variant-numeric: tabular-nums; }
  .rule .cut { grid-column: 1 / -1; margin: 0; font-size: 13px; color: var(--soft); }
  .small { font-size: 13px; color: var(--soft); }
  .mono { font-family: var(--mono); font-size: 13px; }
  .frozen { margin: 8px 0; padding: 10px 14px; border-left: 3px solid var(--blue); background: var(--panel-2); font-size: 14px; line-height: 1.55; }
  .cert { margin: 6px 0; }
  .cert dt { font-size: 13px; font-weight: 600; color: var(--ink-2); margin-top: 7px; text-transform: capitalize; }
  .cert dd { margin: 0; font-size: 14px; line-height: 1.5; }
  .flaglist { list-style: none; margin: 0 0 8px; padding: 0; font-size: 14px; }
  .flaglist li { display: flex; gap: 7px; align-items: baseline; padding: 4px 0; border-top: 1px solid #e1ebf1; }
  .flaglist li.on { font-weight: 600; }
  .flagdot { width: 7px; height: 7px; border-radius: 50%; background: #c4d5e6; flex: none; display: inline-block; }
  .flaglist li.on .flagdot { background: #10233d; }
  @media (max-width: 860px) { .rules-grid { grid-template-columns: 1fr; } }
</style>
