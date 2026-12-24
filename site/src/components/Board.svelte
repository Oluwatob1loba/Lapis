<script>
  import TileCard from "./TileCard.svelte";

  let { board, rules = [], seriesMeta = {}, provByTile = {}, annotate = (s) => s, onRule, benchmarks = {} } = $props();

  let tiles = $derived(board.tiles || []);
  let ruleById = $derived(Object.fromEntries(rules.map((r) => [r.id, r])));
</script>

<h2 class="sec">US board</h2>
<p class="lede">
  The five domain tiles are navigation, not the state. Each headline is one rule output; the state is the full read behind
  it. The first object page is the <a href="#/rates">US rate complex</a>, where the whole complex is answered in seven
  questions. The other object pages come next.
</p>

<h2 class="sec">State board</h2>
<p class="lede">
  Each tile is one rule from <span class="small">docs/12</span>, version 1.0. The dot strip shows the monthly history of
  the tile's label, from 2010 where the inputs reach that far. The two thin rows under the strip are naive benchmarks:
  repeating last month's label, and always the most common label. The table lists every input, its last observation and
  the feature the rule reads.
</p>

<div class="grid">
  {#each tiles as t}
    <TileCard
      tile={t}
      {seriesMeta}
      prov={provByTile[t.id]}
      {annotate}
      {onRule}
      bench={benchmarks[t.rule_id] || null}
    />
  {/each}
</div>
