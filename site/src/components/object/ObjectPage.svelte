<script>
  // One shared page for all 27 objects. Map and side card first, then the eight questions and blocks.
  import MapSection from "../map/MapSection.svelte";
  import ObjectHeader from "./ObjectHeader.svelte";
  import EightLines from "./EightLines.svelte";
  import VectorStrip from "./VectorStrip.svelte";
  import MainChart from "./MainChart.svelte";
  import CrossSection from "./CrossSection.svelte";
  import Composition from "./Composition.svelte";
  import Links from "./Links.svelte";
  import Certainty from "./Certainty.svelte";
  import PricedIn from "./PricedIn.svelte";
  import ReadChange from "./ReadChange.svelte";
  import LegTable from "./LegTable.svelte";
  import RulePanel from "./RulePanel.svelte";

  let { obj, seriesMap = {}, library = null, holdNode = null } = $props();
  let openBlocks = $state({});
  let tileLights = $state(null);
  let toggle = (id) => (openBlocks[id] = !openBlocks[id]);
  function jump(id) {
    openBlocks[id] = true;
    requestAnimationFrame(() => document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" }));
  }
  let headline = $derived(obj.eight_lines?.[1]?.text || "");
</script>

{#if library && obj.map}
  <MapSection map={obj.map} {library} {headline} asOf={obj.as_of} {holdNode} lit={tileLights} />
{/if}

<div class="object-page">
  <ObjectHeader {obj} />
  <EightLines lines={obj.eight_lines} lights={obj.lights || {}} onJump={jump} onTileLight={(ids) => (tileLights = ids)} />
  <VectorStrip dimensions={obj.dimensions} />
  <MainChart chart={obj.main_chart} />
  <CrossSection cross={obj.cross_section} compare_tabs={obj.compare_tabs} />
  <Composition items={obj.composition} open={!!openBlocks.composition} onToggle={toggle} />
  <Links links={obj.links} open={!!openBlocks.links} onToggle={toggle} />
  <Certainty items={obj.certainty} counts={obj.state_counts} open={!!openBlocks.certainty} onToggle={toggle} />
  <PricedIn priced_in={obj.priced_in} open={!!openBlocks["priced-in"]} onToggle={toggle} />
  <ReadChange read_change={obj.read_change} open={!!openBlocks["read-change"]} onToggle={toggle} />
  <LegTable {obj} {seriesMap} />
  <RulePanel {obj} />
</div>

<style>
  .object-page { padding-bottom: 24px; }
  :global(.obj-block .small) { font-size: 12px; color: var(--ink2); }
</style>
