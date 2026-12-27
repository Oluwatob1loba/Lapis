<script>
  import CollapsibleBlock from "./CollapsibleBlock.svelte";
  let { priced_in, open = false, onToggle } = $props();
</script>

<CollapsibleBlock id="priced-in" title="What is priced in?"
                  summary="Break-even rates, not a forecast." {open} {onToggle}>
  <p>{priced_in?.text || "Not a traded object. Nothing is priced in here."}</p>
</CollapsibleBlock>
