<script>
  // Shared Links engine: every line on this page's map with its reason, test, confusers and source.
  // On the links page it lists every link on the desk and adds the claim card where one exists.
  let { library = null, obj, claims = {} } = $props();
  let filter = $state("all");
  let nodesById = $derived(Object.fromEntries((library?.nodes || []).map((n) => [n.id, n])));
  let linksById = $derived(Object.fromEntries((library?.links || []).map((l) => [l.id, l])));
  let pageLinks = $derived((obj.map?.links || []).map((id) => linksById[id]).filter(Boolean));
  let counts = $derived({
    all: pageLinks.length,
    identity: pageLinks.filter((l) => l.kind === "identity").length,
    hypothesis: pageLinks.filter((l) => l.kind !== "identity").length,
  });
  let shown = $derived(
    (filter === "all" ? pageLinks : pageLinks.filter((l) => (filter === "identity" ? l.kind === "identity" : l.kind !== "identity")))
      .map((e) => ({ ...e, card: e.edge_id && claims[e.edge_id] ? claims[e.edge_id] : null }))
  );

  function label(id) {
    return nodesById[id]?.label || id;
  }
  function showOnMap(id) {
    window.dispatchEvent(new CustomEvent("lapis:show-node", { detail: id }));
  }
</script>

<div class="lfilters" role="group" aria-label="Filter lines">
  <button type="button" class="pill" aria-pressed={filter === "all"} onclick={() => (filter = "all")}>All {counts.all}</button>
  <button type="button" class="pill" aria-pressed={filter === "identity"} onclick={() => (filter = "identity")}>Arithmetic {counts.identity}</button>
  <button type="button" class="pill" aria-pressed={filter === "hypothesis"} onclick={() => (filter = "hypothesis")}>Theory {counts.hypothesis}</button>
</div>

<div class="link-list">
  {#each shown as e (e.id)}
    <details class="link-item">
      <summary>
        <b>{label(e.from)} to {label(e.to)}</b>
        <span>{e.sign > 0 ? "Same way" : "Opposite ways"}</span>
        <span>{e.kind === "identity" ? "Arithmetic" : "Theory"}</span>
      </summary>
      <dl>
        <dt>Why it should hold</dt>
        <dd>{e.why}</dd>
        <dt>What would prove it wrong</dt>
        <dd>{e.wrong_if}</dd>
        {#if e.can_fool_you}
          <dt>What can fool you</dt>
          <dd>{e.can_fool_you}</dd>
        {/if}
        <dt>Delay</dt>
        <dd>{e.lag || "not claimed"}</dd>
        <dt>Source</dt>
        <dd>
          {e.basis}{e.claim_ref ? `, claim ${e.claim_ref}` : ""}.
          {#if e.reading && e.reading.length}
            {#each e.reading as r, i (r[1])}<a href={r[1]} target="_blank" rel="noreferrer">{r[0]}</a>{#if i < e.reading.length - 1}; {/if}{/each}
          {:else}
            No outside source attached.
          {/if}
        </dd>
        {#if e.card && e.card.claim}
          <dt>Prediction</dt>
          <dd>{e.card.claim.prediction}</dd>
          <dt>What would count against it</dt>
          <dd>{e.card.claim.against}</dd>
          <dt>Test window</dt>
          <dd>{e.card.claim.test_window}. {e.card.claim.test_window_note}</dd>
          {#if e.card.claim.confounders && e.card.claim.confounders.length}
            <dt>Confounders</dt>
            <dd>
              <ul>
                {#each e.card.claim.confounders as c (c)}<li>{c}</li>{/each}
              </ul>
            </dd>
          {/if}
          <dt>Why not causal yet</dt>
          <dd>{e.card.claim.why_not_causal}</dd>
          <dt>Trial</dt>
          <dd>{e.card.claim.claim_id}, {e.card.claim.status}, rung {e.card.claim.rung}. {e.card.trial ? `Trial ${e.card.trial.trial_id}: ${e.card.trial.outcome}.` : "No trial attached."}</dd>
        {/if}
        <dt>Follow it</dt>
        <dd><button type="button" class="pill" onclick={() => showOnMap(e.from)}>Show on the map</button></dd>
      </dl>
    </details>
  {:else}
    <p class="small">No line matches this filter.</p>
  {/each}
</div>

<style>
  .lfilters { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 12px; }
  .pill {
    border: 1px solid var(--line); background: var(--panel); color: var(--ink); border-radius: 20px;
    padding: 7px 12px; font-size: 14px; cursor: pointer; min-height: 36px;
  }
  .pill:hover { border-color: var(--blue); }
  .pill[aria-pressed="true"] { background: var(--navy); color: #fff; border-color: var(--navy); }
  .link-list { display: grid; gap: 8px; }
  .link-item { border: 1px solid var(--line); border-radius: 5px; background: var(--panel); padding: 10px 14px; }
  .link-item summary { display: flex; flex-wrap: wrap; gap: 6px 16px; align-items: baseline; cursor: pointer; min-height: 24px; }
  .link-item summary b { font-weight: 600; font-size: 15px; }
  .link-item summary span { font-size: 13px; color: var(--soft); }
  dl { display: grid; grid-template-columns: 190px minmax(0, 1fr); gap: 5px 14px; margin: 12px 0 2px; font-size: 14px; }
  dt { font-weight: 600; color: var(--ink-2); }
  dd { margin: 0; line-height: 1.5; }
  a { color: var(--blue); }
  .small { font-size: 13px; color: var(--soft); }
  @media (max-width: 640px) { dl { grid-template-columns: 1fr; gap: 2px 0; } dd { margin-bottom: 8px; } }
</style>
