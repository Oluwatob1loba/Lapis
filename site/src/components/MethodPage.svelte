<script>
  // Short first version of the method page. Full text comes with the reference pages step.
  const QUESTIONS = [
    ["What is it?", "Two people can use one word for two measures."],
    ["Where does it stand?", "A number means little until you compare it with its own past."],
    ["Which way is it going?", "One month and one year can point in different directions. Both are shown."],
    ["What is it made of?", "A total can stand still while its parts move apart."],
    ["What is moving it?", "Things that move together are not always cause and effect. Each link says what kind it is."],
    ["How sure are we?", "Data is late, revised and sometimes wrong."],
    ["What is priced in?", "Market prices hold expectations and a charge for risk. They are not forecasts."],
    ["What would change this read?", "It tells you when to look again."],
  ];
  const STATES = [
    ["Missing", "No free source, terms not read, or a period was never published. The reason is printed."],
    ["Late", "The number is older than its expected release window. The reason and the age are printed."],
    ["Provisional", "Fewer than 24 months or 8 quarters since a break. No percentile word is shown."],
    ["Short history", "The window is shorter than 10 years. The window is printed beside the percentile."],
    ["Insufficient", "The rule lacks inputs. No label is given and the missing count is printed."],
    ["Estimate", "A model or a survey made the value. Whose model is printed."],
    ["Revised", "A stored value changed. First and latest values are shown at the same size."],
    ["Closed series", "The series ended on purpose. It is never shown as late."],
    ["Not built", "The page is planned. The questions, planned legs and build step are shown."],
    ["Error", "A block did not load. The rest of the page is unaffected and the raw file is linked."],
  ];
</script>

<div class="ref-page method-page">
  <p class="small">Reference</p>
  <h1>How the desk works</h1>
  <p class="lede">
    Lapis is a local-first macro desk built from free public data. It shows where things stand, how sure that is, and
    where each number came from. It never says what to do, what will happen, or whether things are good.
  </p>

  <h2>Seven questions, in this order</h2>
  <p>Every object page answers the same eight questions. The first seven are below; the eighth says when to look again.</p>
  <dl class="why-list">
    {#each QUESTIONS as [q, why]}
      <dt>{q}</dt>
      <dd>{why}</dd>
    {/each}
  </dl>

  <h2>Eight lines, then the evidence</h2>
  <p>
    Each object page opens with eight plain sentences, one per question. Every sentence is filled with numbers from the
    store by code. No model writes them. If a number is missing, the sentence says so. The evidence sits below the eight
    lines and opens on demand, so a reader can stop at the sentences or go deeper.
  </p>

  <h2>States</h2>
  <p>A missing or late number is shown as a state with its reason, never filled in or carried forward.</p>
  <dl class="why-list states-list">
    {#each STATES as [name, text]}
      <dt>{name}</dt>
      <dd>{text}</dd>
    {/each}
  </dl>

  <h2>The causal ladder</h2>
  <ul class="method-list">
    <li><b>Identity.</b> Arithmetic or definition. No estimation and no claim.</li>
    <li><b>Association.</b> Two series move together. The sign is not claimed as a cause.</li>
    <li><b>Hypothesis.</b> A written claim with a mechanism, a prediction that can fail, and a test window.</li>
    <li><b>Causal.</b> Needs a design. No link on the desk carries this label yet.</li>
  </ul>

  <h2>Limits</h2>
  <ul class="method-list">
    <li>No advice, no forecasts, no score for a country and no ranking of countries or objects.</li>
    <li>Words come from a separate rule for each place. Words are not comparable as amounts.</li>
    <li>Where terms are not read, the source is linked and only derived values are shown.</li>
    <li>Every number carries its source, period and published date. A gap is named, never filled silently.</li>
  </ul>

  <p class="small"><a href="#/rules">Rules and their record</a> &middot; <a href="#/glossary">Words</a> &middot; <a href="#/links">Links between things</a></p>
</div>

<style>
  .method-page h2 { margin: 18px 0 6px; font-size: 17px; font-weight: 600; }
  .method-page p { margin: 4px 0; max-width: 75ch; }
  .why-list { display: grid; grid-template-columns: max-content 1fr; gap: 4px 16px; margin: 6px 0; }
  .why-list dt { font-weight: 600; }
  .why-list dd { margin: 0; color: var(--ink2); }
  .method-list { margin: 4px 0; padding-left: 20px; }
  .method-list li { margin: 3px 0; }
  @media (max-width: 700px) {
    .why-list { grid-template-columns: 1fr; gap: 0; }
    .why-list dd { margin-bottom: 6px; }
  }
</style>
