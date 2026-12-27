<script>
  // Frozen rule text is shown as a document in quotation marks (C-17). It is excluded from copy scans.
  let { obj } = $props();
  let open = $state(false);
  let rule = $derived(obj.rule || {});
  let bench = $derived(obj.benchmark || {});
  let chance = $derived(
    bench.chance_rate === null || bench.chance_rate === undefined ? "n/a" :
    `${(bench.chance_rate * 100).toFixed(1)}% (5th to 95th percentile ${(bench.chance_p05 * 100).toFixed(1)} to ${(bench.chance_p95 * 100).toFixed(1)}%)`
  );
</script>

<section class="obj-block" id="rule-panel" aria-label="Frozen rule and record" data-frozen-rule>
  <button type="button" class="block-toggle" aria-expanded={open} onclick={() => (open = !open)}>
    <span class="tmark">{open ? "−" : "+"}</span>
    <span>Frozen rule and record</span>
    <span class="small">{rule.id} version {rule.version || "1.0"}, trial {bench.trial_id || obj.trial_id}.</span>
  </button>
  {#if open}
    <blockquote class="frozen">"{rule.text || ""}"</blockquote>
    <dl class="rule-meta">
      <dt>Rule</dt><dd><span class="mono">{rule.id}</span> version {rule.version || "1.0"}. Hash <span class="mono">{String(rule.sha256 || "").slice(0, 16)}</span>.</dd>
      <dt>Trial</dt><dd><span class="mono">{bench.trial_id || obj.trial_id}</span>. {bench.vintage_policy || ""}</dd>
      <dt>Record</dt><dd>{bench.sample?.months || "n/a"} months. Repeats last label {(bench.persistence_share || 0) * 100 > 0 ? ((bench.persistence_share || 0) * 100).toFixed(1) + "%" : "n/a"} of months. After a label change, hit rate {bench.hit_rate?.rate === null || bench.hit_rate?.rate === undefined ? "n/a" : (bench.hit_rate.rate * 100).toFixed(1) + "%"} (n = {bench.hit_rate?.n ?? "n/a"}). Chance rate {chance}. {bench.chance_caption || "Describes how labels behaved. It is not a forecast score."}</dd>
    </dl>
  {/if}
</section>

<style>
  .block-toggle {
    width: 100%; display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap;
    border: 0; border-top: 1px solid var(--line); padding: 10px 0; background: none;
    font: inherit; font-size: 17px; font-weight: 600; color: var(--ink); text-align: left; cursor: pointer;
  }
  .tmark { font-size: 17px; width: 14px; }
  .frozen { margin: 8px 0; padding: 10px 14px; border-left: 3px solid var(--line); background: var(--bg2); font-size: 13px; line-height: 1.55; }
  .rule-meta { margin: 8px 0; display: grid; grid-template-columns: 70px 1fr; gap: 6px 12px; font-size: 13px; }
  .rule-meta dt { font-weight: 600; color: var(--ink2); }
  .rule-meta dd { margin: 0; }
  .mono { font-family: var(--mono); font-size: 12px; }
</style>
