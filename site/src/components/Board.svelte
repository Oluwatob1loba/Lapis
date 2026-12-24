<script>
  import TileCard from "./TileCard.svelte";
  import { polClass, tileFigure } from "../lib/format.js";

  let { board, rules = [], seriesMeta = {}, provByTile = {}, annotate = (s) => s, onRule, benchmarks = {} } = $props();

  let tiles = $derived(board.tiles || []);
  let ruleById = $derived(Object.fromEntries(rules.map((r) => [r.id, r])));
  let top = $derived(tiles.map((t) => ({ t, fig: tileFigure(t) })));
</script>

<h2 class="sec">Top five now</h2>
<p class="lede">
  The five state tiles in fixed order. Each line gives the label, the one number behind it, and the secondary reading.
  Click a tile's rule button for the definition, inputs and timing.
</p>

<div class="topfive">
  <ol>
    {#each top as { t, fig }}
      <li>
        <span class="tf-dim">{t.title}</span>
        <span class="tf-state"><b class={polClass(t.label)}>{t.label}</b>{#if t.sublabel} <span class={polClass(t.sublabel)}>/ {t.sublabel}</span>{/if}</span>
        <span class="tf-why"><b>{fig.figure}</b>{#if fig.note}; {fig.note}{/if}.</span>
      </li>
    {/each}
  </ol>
</div>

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
