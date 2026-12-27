<script>
  // Shared closed-by-default block. Title carries a one-line summary, never only a title.
  let { id, title, summary = "", open = false, onToggle, children } = $props();
</script>

<section class="obj-block" {id} aria-label={title}>
  <button type="button" class="block-toggle" aria-expanded={open} onclick={() => onToggle?.(id)}>
    <span class="tmark">{open ? "−" : "+"}</span>
    <span>{title}</span>
    {#if summary}<span class="small">{summary}</span>{/if}
  </button>
  {#if open}
    {@render children()}
  {/if}
</section>

<style>
  .obj-block { margin: 0 0 6px; }
  .block-toggle {
    width: 100%; display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap;
    border: 0; border-top: 1px solid var(--line); padding: 10px 0; background: none;
    font: inherit; font-size: 17px; font-weight: 600; color: var(--ink); text-align: left; cursor: pointer;
  }
  .tmark { font-size: 17px; width: 14px; }
</style>
