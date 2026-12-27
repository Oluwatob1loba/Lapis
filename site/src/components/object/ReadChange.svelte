<script>
  import CollapsibleBlock from "./CollapsibleBlock.svelte";
  import { signed } from "../../lib/format.js";
  let { read_change, open = false, onToggle } = $props();
  let flags = $derived(read_change?.flags || []);
  let active = $derived(read_change?.active_flags || []);
</script>

<CollapsibleBlock id="read-change" title={read_change?.title || "What would change this read"}
                  summary="{active.length} of {flags.length} active now." {open} {onToggle}>
  <ul class="flags">
    {#each flags as x (x.id)}
      <li class={x.active ? "on" : ""}>
        <span class="fmark">{x.active ? "◆" : "◇"}</span>
        <span>{x.text}</span>
        <span class="small">now {signed(x.value, 1)} {x.unit}</span>
        <span class="mono">{x.id}</span>
      </li>
    {/each}
  </ul>
  <p class="small">{read_change?.footer || ""}</p>
</CollapsibleBlock>

<style>
  .flags { list-style: none; margin: 6px 0; padding: 0; }
  .flags li { padding: 3px 0; display: flex; gap: 8px; flex-wrap: wrap; align-items: baseline; }
  .flags li.on { font-weight: 600; }
  .fmark { color: var(--ink); }
  .mono { font-family: var(--mono); font-size: 12px; color: var(--ink2); }
</style>
