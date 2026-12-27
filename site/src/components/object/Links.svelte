<script>
  import CollapsibleBlock from "./CollapsibleBlock.svelte";
  let { links = [], open = false, onToggle } = $props();
  let showAll = $state(false);
  let shown = $derived(showAll ? links : links.slice(0, 3));
  let identities = $derived(links.filter((l) => l.kind === "identity").length);
  let hypotheses = $derived(links.length - identities);
</script>

<CollapsibleBlock id="links" title="What is moving it?"
                  summary="{identities} identities, {hypotheses} hypotheses." {open} {onToggle}>
  <ul class="links-list">
    {#each shown as l (l.id)}
      <li>
        <span>{l.text}</span>
        <span class="small">{l.other_label}: {l.other_value}%.</span>
      </li>
    {/each}
  </ul>
  {#if links.length > 3}
    <button type="button" class="ctrl" onclick={() => (showAll = !showAll)}>
      {showAll ? "Show fewer" : `Show all ${links.length} links`}
    </button>
  {/if}
</CollapsibleBlock>

<style>
  .links-list { margin: 6px 0; padding-left: 18px; }
  .links-list li { padding: 4px 0; }
  .ctrl { min-height: 24px; padding: 2px 8px; font-size: 12px; border: 1px solid var(--line); border-radius: 3px; background: var(--bg); color: var(--ink); cursor: pointer; }
</style>
