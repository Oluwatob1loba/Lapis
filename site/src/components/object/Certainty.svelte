<script>
  import CollapsibleBlock from "./CollapsibleBlock.svelte";
  let { items = [], counts = {}, open = false, onToggle } = $props();
  const LABEL = {
    freshness: "Freshness", revisions: "Revisions", disagreement: "Disagreement",
    breadth: "Breadth", rule_record: "Rule record"
  };
</script>

<CollapsibleBlock id="certainty" title="How sure are we?"
                  summary="{counts.legs ?? 0} of {counts.present ?? 0} legs, {counts.late ?? 0} late, {counts.missing ?? 0} missing."
                  {open} {onToggle}>
  <dl class="cert">
    {#each items as line (line.label)}
      <dt>{LABEL[line.label] || line.label}</dt>
      <dd>{line.text}</dd>
    {/each}
  </dl>
</CollapsibleBlock>

<style>
  .cert { margin: 6px 0; }
  .cert dt { font-size: 13px; font-weight: 600; color: var(--ink2); margin-top: 6px; }
  .cert dd { margin: 0; font-size: 13px; line-height: 1.45; color: var(--ink); }
</style>
