<script>
  // A planned object page. It shows the eight questions, the question 1 copy, the planned legs and the build step.
  let { obj } = $props();

  const QUESTIONS = [
    "What is it?",
    "Where does it stand?",
    "Which way is it going?",
    "What is it made of?",
    "What is moving it?",
    "How sure are we?",
    "What is priced in?",
    "What would change this read?",
  ];
</script>

<div class="not-built" data-not-built={obj.id}>
  <header class="nb-head">
    <p class="small">{obj.place}</p>
    <h1>{obj.title}</h1>
    <p class="nb-state"><span class="state-badge notbuilt">Not built</span></p>
    <p class="nb-def">{obj.definition}</p>
  </header>

  <section class="nb-block">
    <h2>What is it?</h2>
    <p>{obj.question1 || obj.definition}</p>
  </section>

  <section class="nb-block">
    <h2>The questions every page answers</h2>
    <dl class="nb-questions">
      {#each QUESTIONS as q}
        <dt>{q}</dt>
        <dd>Not built.</dd>
      {/each}
    </dl>
  </section>

  <section class="nb-block">
    <h2>Planned legs</h2>
    {#if obj.planned_legs && obj.planned_legs.length}
      <ul class="nb-legs">
        {#each obj.planned_legs as leg}
          <li>{leg}</li>
        {/each}
      </ul>
    {:else}
      <p>No legs are listed yet.</p>
    {/if}
  </section>

  <section class="nb-block">
    <h2>When it is built</h2>
    <p>Build step {obj.step}. No rule and no data are published for this page yet.</p>
    <p class="small">
      <a href={"#/" + (obj.place_id || "")}>{obj.place} home</a> &middot;
      <a href="#/">Board</a>
    </p>
  </section>
</div>

<style>
  .not-built { padding-bottom: 24px; }
  .nb-head h1 { margin: 2px 0 6px; }
  .nb-state { margin: 0 0 8px; }
  .nb-def { margin: 0 0 12px; font-size: 17px; color: var(--ink); }
  .nb-block { margin: 18px 0; }
  .nb-block h2 { margin: 0 0 6px; font-size: 17px; font-weight: 600; }
  .nb-block p { margin: 4px 0; }
  .nb-questions { display: grid; grid-template-columns: max-content 1fr; gap: 4px 16px; margin: 0; }
  .nb-questions dt { font-weight: 600; }
  .nb-questions dd { margin: 0; color: var(--ink2); }
  .nb-legs { margin: 4px 0 0; padding-left: 20px; columns: 2; column-gap: 28px; }
  .nb-legs li { margin: 0 0 3px; break-inside: avoid; }
  @media (max-width: 700px) {
    .nb-legs { columns: 1; }
    .nb-questions { grid-template-columns: 1fr; gap: 0; }
    .nb-questions dd { margin-bottom: 6px; }
  }
</style>
