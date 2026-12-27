<script>
  let { graph = null, annotate = (s) => s } = $props();

  let edges = $derived(graph ? graph.edges : []);
  let kind = $state("all");
  let hyp = $derived(edges.filter((e) => e.edge_type === "hypothesis" && (kind === "all" || kind === "hypothesis")));
  let ident = $derived(edges.filter((e) => e.edge_type === "identity" && (kind === "all" || kind === "identity")));
  let nHyp = $derived(edges.filter((e) => e.edge_type === "hypothesis").length);
  let nIdent = $derived(edges.filter((e) => e.edge_type === "identity").length);
  let nodeById = $derived(Object.fromEntries((graph ? graph.nodes : []).map((n) => [n.id, n])));

  let title = (id) => (nodeById[id] ? nodeById[id].title : id);
  let from = (src) => String(src || "").split("+").map((t) => title(t)).join(" and ");
  let to = (dst) => title(dst);
  let lag = (e) => (e.lag_value === 0 ? "same period" : "within " + e.lag_value + " " + e.lag_unit);
</script>

<div class="ref-page">
  <p class="small">Reference</p>
  <h1>Links between things</h1>
  <p class="lede">
    Twelve links between US series: {nIdent} are arithmetic identities and {nHyp} are hypotheses. Each hypothesis has a
    written claim card: the mechanism, a prediction that can fail, what would count against it, the test window, and why
    it is not called causal yet. No link is causal: a causal label needs a design.
  </p>

  <div class="legbar" role="group" aria-label="Filter by type">
    <button type="button" class={kind === "all" ? "ctrl active" : "ctrl"} onclick={() => (kind = "all")}>All ({edges.length})</button>
    <button type="button" class={kind === "identity" ? "ctrl active" : "ctrl"} onclick={() => (kind = "identity")}>Identity ({nIdent})</button>
    <button type="button" class={kind === "hypothesis" ? "ctrl active" : "ctrl"} onclick={() => (kind = "hypothesis")}>Hypothesis ({nHyp})</button>
  </div>

  {#if kind !== "identity"}
    <h2 class="sub">Hypothesis links ({hyp.length})</h2>
    <div class="edges">
      {#each hyp as e (e.edge_id)}
        <article class="edge" id={"edge-" + e.edge_id}>
          <div class="edge-head">
            <span class="edge-id">{e.edge_id}</span>
            <span class="edge-title">{e.claim ? e.claim.title : e.edge_id}</span>
            <span class="edge-type">hypothesis</span>
          </div>
          <div class="edge-path">
            {from(e.src)} &rarr; {to(e.dst)} &middot; {lag(e)} &middot; trial {e.trial_id}
            ({e.trial ? e.trial.outcome : "planned"}) &middot; sign {e.sign}
          </div>
          {#if e.claim}
            <dl class="edge-fields">
              <dt>Mechanism</dt>
              <dd>{@html annotate(e.claim.mechanism)}</dd>
              <dt>Prediction</dt>
              <dd>{@html annotate(e.claim.prediction)}</dd>
              <dt>What would count against it</dt>
              <dd>{@html annotate(e.claim.against)}</dd>
              <dt>Test window</dt>
              <dd>{e.claim.test_window}. {@html annotate(e.claim.test_window_note)}</dd>
              {#if e.claim.confounders && e.claim.confounders.length}
                <dt>Confounders</dt>
                <dd>
                  <ul>
                    {#each e.claim.confounders as c}
                      <li>{@html annotate(c)}</li>
                    {/each}
                  </ul>
                </dd>
              {/if}
              <dt>Why not causal yet</dt>
              <dd>{@html annotate(e.claim.why_not_causal)}</dd>
              <dt>Source</dt>
              <dd>{@html annotate(e.claim.source)}</dd>
            </dl>
            <div class="edge-sha">card {e.claim.file} &middot; sha256 {e.claim.sha256.slice(0, 12)}</div>
          {/if}
        </article>
      {/each}
    </div>
  {/if}

  {#if kind !== "hypothesis"}
    <h2 class="sub">Identity links ({ident.length})</h2>
    <p class="small">Arithmetic or definitional links. No estimation, no trial, no claim card.</p>
    <div class="table-wrap">
      <table class="data">
        <thead>
          <tr>
            <th scope="col">Link</th>
            <th scope="col">From</th>
            <th scope="col">To</th>
            <th scope="col">Formula</th>
          </tr>
        </thead>
        <tbody>
          {#each ident as e (e.edge_id)}
            <tr>
              <td>{e.edge_id}</td>
              <td>{from(e.src)}</td>
              <td>{to(e.dst)}</td>
              <td>{@html annotate(e.mechanism)}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/if}
</div>
