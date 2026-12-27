<script>
  import CollapsibleBlock from "./CollapsibleBlock.svelte";
  let { items = [], open = false, onToggle } = $props();
</script>

<CollapsibleBlock id="composition" title="What is it made of?"
                  summary="{items.length} parts, whole and residual." {open} {onToggle}>
  <div class="comp-list">
    {#each items as c (c.id)}
      <div class="comp-row">
        <div class="comp-name">{c.label} {#if c.kind === "estimate"}<span class="state-badge">estimate</span>{/if}</div>
        <div class="comp-eq">
          <span>{c.whole.value}% {c.whole.label}</span>
          <span>=</span>
          {#each c.parts as p, i}
            {#if i > 0}<span>+</span>{/if}
            <span>{p.value}% {p.label}</span>
          {/each}
          <span class="small">residual {c.residual} pp</span>
        </div>
        <div class="small">{c.note}</div>
      </div>
    {/each}
  </div>
</CollapsibleBlock>

<style>
  .comp-row { padding: 8px 0; border-top: 1px solid var(--line); }
  .comp-name { font-weight: 600; font-size: 13px; }
  .comp-eq { display: flex; gap: 8px; flex-wrap: wrap; align-items: baseline; font-variant-numeric: tabular-nums; }
  .state-badge { font-size: 12px; border: 1px solid var(--line); border-radius: 3px; padding: 0 5px; }
</style>
