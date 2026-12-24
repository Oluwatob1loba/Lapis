<script>
  let { graph = null, annotate = (s) => s } = $props();

  let edges = $derived(graph ? graph.edges : []);
  let hyp = $derived(edges.filter((e) => e.edge_type === "hypothesis"));
  let ident = $derived(edges.filter((e) => e.edge_type === "identity"));
  let nodeById = $derived(Object.fromEntries((graph ? graph.nodes : []).map((n) => [n.id, n])));

  let title = (id) => (nodeById[id] ? nodeById[id].title : id);
  let from = (src) => String(src || "").split("+").map((t) => title(t)).join(" and ");
  let to = (dst) => title(dst);
  let lag = (e) => (e.lag_value === 0 ? "same period" : "within " + e.lag_value + " " + e.lag_unit);
</script>

<h2 class="sec">Edges and claim cards</h2>
<p class="lede">
  The US reading rests on twelve links between series: six are arithmetic identities and six are hypotheses. Each hypothesis
  has a written claim card: the mechanism, a prediction that can fail, what would count against it, the window to test it,
  and why it is not called causal yet. No edge is causal: a causal label needs a design (docs/12 section 9.4).
</p>

<h3 class="sub">Hypothesis edges ({hyp.length})</h3>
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

<h3 class="sub">Identity edges ({ident.length})</h3>
<p class="small">Arithmetic or definitional links. No estimation, no trial, no claim card.</p>
<div class="table-wrap">
  <table class="data">
    <thead>
      <tr>
        <th>Edge</th>
        <th>From</th>
        <th>To</th>
        <th>Formula</th>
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
