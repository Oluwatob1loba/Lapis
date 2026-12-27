<script>
  // One shared page for all 27 objects. Blocks 0 to 10 in the order set by 03_EXPERIENCE_SPEC.md.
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

  let { obj, seriesMap = {} } = $props();
  let openBlocks = $state({});
  let toggle = (id) => (openBlocks[id] = !openBlocks[id]);
  function jump(id) {
    openBlocks[id] = true;
    requestAnimationFrame(() => document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" }));
  }
</script>

<div class="object-page">
  <ObjectHeader {obj} />
  <EightLines lines={obj.eight_lines} onJump={jump} />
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
