<script>
  import { onMount } from "svelte";
  import { loadAll } from "./lib/data.js";
  import { makeAnnotator } from "./lib/annotate.js";
  import { fmtDate, fmtDateTime, shortName } from "./lib/format.js";
  import GlossaryTip from "./components/GlossaryTip.svelte";
  import Board from "./components/Board.svelte";
  import InflationCockpit from "./components/InflationCockpit.svelte";
  import RatesPanel from "./components/RatesPanel.svelte";
  import RatesComplex from "./components/RatesComplex.svelte";
  import ReleaseLedger from "./components/ReleaseLedger.svelte";
  import GlossaryPage from "./components/GlossaryPage.svelte";
  import RulePanel from "./components/RulePanel.svelte";
  import EdgesPanel from "./components/EdgesPanel.svelte";

  const ROUTES = ["board", "inflation", "rates", "edges", "releases", "glossary"];
  const NAV = [
    ["board", "Board"],
    ["inflation", "Inflation cockpit"],
    ["rates", "US rate complex"],
    ["edges", "Edges"],
    ["releases", "Releases"],
    ["glossary", "Glossary"],
  ];

  let data = $state(null);
  let error = $state(null);
  let route = $state("board");
  let ruleTile = $state(null);
  let horizon = $state("6m");

  onMount(async () => {
    try {
      data = await loadAll();
    } catch (e) {
      error = String(e.message || e);
    }
    const setRoute = () => {
      const h = (location.hash || "#/board").replace(/^#\/?/, "");
      route = ROUTES.includes(h) ? h : "board";
    };
    setRoute();
    window.addEventListener("hashchange", setRoute);
  });

  let board = $derived(data ? data.board : null);
  let seriesMap = $derived(data ? Object.fromEntries(data.series.series.map((s) => [s.id, s])) : {});
  let provByTile = $derived(
    data ? Object.fromEntries(data.provenance.tiles.map((p) => [p.tile, p])) : {}
  );
  let ruleById = $derived(data ? Object.fromEntries(data.rules.rules.map((r) => [r.id, r])) : {});
  let annotate = $derived(data ? makeAnnotator(data.glossary.terms) : (s) => String(s ?? ""));
  let core = $derived(data ? data.series.series.filter((s) => s.role === "core") : []);
  let missingCore = $derived(core.filter((s) => !s.latest && s.policy !== "ephemeral"));
  let present = $derived(core.length - missingCore.length);
  let tiles = $derived(board ? board.tiles : []);

  function go(r) {
    location.hash = "#/" + r;
  }
</script>

<header class="top">
  <div class="top-inner">
    <div class="brand">Macro Desk <small>United States &middot; Stage 1</small></div>
    <nav class="nav" aria-label="Views">
      {#each NAV as [key, label]}
        <button class={route === key ? "active" : ""} onclick={() => go(key)}>{label}</button>
      {/each}
    </nav>
    <span class="spacer"></span>
    <div class="countries" aria-label="Countries">
      <span class="country on">United States</span>
      <span class="country off" title="Not ready. Builds after the US gate passes.">China &middot; not ready</span>
      <span class="country off" title="Not ready. Builds after the US gate passes.">Nigeria &middot; not ready</span>
    </div>
  </div>
</header>

<main class="wrap">
  {#if error}
    <div class="err">Could not load the data files: {error}</div>
  {:else if !data}
    <div class="strip">Loading the desk data...</div>
  {:else}
    <div class="strip">
      <span>State date <b class="num">{fmtDate(board.as_of)}</b></span>
      <span>Data cutoff <b class="num">{fmtDate(tiles.length ? tiles[0].data_cutoff : board.as_of)}</b></span>
      <span>Generated <b class="num">{fmtDateTime(board.generated_at)}</b></span>
      <span>Rules <b class="num">{tiles.length}</b> at version {tiles.length ? tiles[0].rule_version : "1.0"}</span>
      <span>
        Series <b class="num">{present} of {core.length}</b> present
        {#if missingCore.length}
          <span class="small">(missing: {missingCore.map((s) => shortName(s.id, seriesMap)).join(", ")})</span>
        {/if}
      </span>
      {#if route !== "rates"}
        <span class="small" title="State labels describe the current state and do not depend on the horizon. The horizon applies to forecasts in the asset module.">
          Horizon
          {#each ["3m", "6m", "12m"] as h}
            <button class="btn" style={horizon === h ? "background:var(--ink); color:var(--card); border-color:var(--ink)" : ""} onclick={() => (horizon = h)}>{h}</button>
          {/each}
        </span>
      {/if}
    </div>

    {#if route === "board"}
      <Board
        {board}
        rules={data.rules.rules}
        {seriesMap}
        {provByTile}
        {annotate}
        benchmarks={data.benchmarks.rules}
        onRule={(t) => (ruleTile = t)}
      />
    {:else if route === "inflation"}
      <InflationCockpit {board} {seriesMap} />
    {:else if route === "rates"}
      {#if data.rates}
        <RatesComplex rates={data.rates} {seriesMap} {board} {annotate} terms={data.glossary.terms} />
      {:else}
        <RatesPanel {board} {seriesMap} />
      {/if}
    {:else if route === "edges"}
      <EdgesPanel graph={data.graph} {annotate} />
    {:else if route === "releases"}
      <ReleaseLedger releases={data.releases} {seriesMap} />
    {:else if route === "glossary"}
      <GlossaryPage terms={data.glossary.terms} {annotate} />
    {/if}

    <div class="footer-note">
      Macro Desk, United States module. Sources: US Treasury, NY Fed, Treasury DTS, Treasury FiscalData, BLS, BEA, and DOL
      via FRED as an ephemeral convenience read. Labels are outputs of rule version 1.0 in <span class="small">docs/12</span>
      and the rate complex rule in <span class="small">docs/13</span>; they are descriptions of the current state, not
      forecasts. Every tile opens its rule, inputs, timing, sources and how the rule has scored against naive benchmarks.
    </div>
  {/if}
</main>

{#if data}
  <GlossaryTip terms={data.glossary.terms} />
{/if}

{#if ruleTile && data}
  <RulePanel
    tile={ruleTile}
    rule={ruleById[ruleTile.rule_id]}
    {seriesMap}
    prov={provByTile[ruleTile.id]}
    {annotate}
    bench={data.benchmarks.rules[ruleTile.rule_id] || null}
    onClose={() => (ruleTile = null)}
  />
{/if}
