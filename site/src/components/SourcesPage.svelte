<script>
  // Sources, health today and every named gap. Short first version.
  let { doc } = $props();
  let sources = $derived(doc?.sources || []);
  let gaps = $derived(doc?.gaps || []);
</script>

<div class="ref-page">
  <p class="small">Reference</p>
  <h1>Sources and gaps</h1>
  <p class="lede">
    {sources.length} live source groups and {gaps.length} named gaps. {doc?.note || ""}
  </p>

  <h2>Live sources</h2>
  <div class="table-wrap">
    <table class="data">
      <thead>
        <tr>
          <th scope="col">Source</th>
          <th scope="col" class="num">Series</th>
          <th scope="col">Latest</th>
          <th scope="col">Terms</th>
          <th scope="col">Health today</th>
        </tr>
      </thead>
      <tbody>
        {#each sources as s (s.name + s.adapter)}
          <tr>
            <td>
              {#if s.url}<a href={s.url} target="_blank" rel="noopener">{s.name}</a>{:else}{s.name}{/if}
              <div class="small mono">{s.adapter}</div>
            </td>
            <td class="num">{s.series}</td>
            <td>{s.latest || "n/a"}</td>
            <td class="small">{s.terms}</td>
            <td>{s.health}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>

  <h2>Gaps</h2>
  <div class="table-wrap">
    <table class="data">
      <thead>
        <tr>
          <th scope="col">Object</th>
          <th scope="col">Leg</th>
          <th scope="col">Reason</th>
        </tr>
      </thead>
      <tbody>
        {#each gaps as g (g.object + g.leg)}
          <tr>
            <td><a href={g.route}>{g.object}</a></td>
            <td>{g.leg}</td>
            <td>{g.reason}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
</div>

<style>
  .ref-page h2 { margin: 18px 0 6px; font-size: 17px; font-weight: 600; }
  .mono { font-family: var(--mono); }
</style>
