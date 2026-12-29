<script>
  // One shared page for all 27 objects (01_UIUX_SPEC.md section 2):
  // headline, map and card; the eight tiles; then the engines.
  import MapSection from "../map/MapSection.svelte";
  import ObjectHeader from "./ObjectHeader.svelte";
  import EightLines from "./EightLines.svelte";
  import Engines from "../engines/Engines.svelte";

  let { obj, seriesMap = {}, library = null, holdNode = null, initialTab = "" } = $props();
  let tileLights = $state(null);
  let headline = $derived(obj.eight_lines?.[1]?.text || "");
</script>

{#if library && obj.map}
  <MapSection map={obj.map} {library} {headline} asOf={obj.as_of} {holdNode} lit={tileLights} />
{/if}

<div class="object-page">
  <ObjectHeader {obj} />
  <EightLines lines={obj.eight_lines} lights={obj.lights || {}} onTileLight={(ids) => (tileLights = ids)} />
  <Engines {obj} {library} {initialTab} />
</div>

<style>
  .object-page { padding-bottom: 24px; }
</style>
