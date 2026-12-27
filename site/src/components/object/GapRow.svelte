<script>
  import StateBadge from "./StateBadge.svelte";
  let { gap } = $props();
</script>

<tr class="missingrow">
  <td>{gap.part}</td>
  <td>{gap.leg}</td>
  <td class="num">n/a</td>
  <td>n/a</td>
  <td><StateBadge state="missing" /></td>
  <td>
    <span>{gap.reason}</span>
    {#if gap.supply}<div class="small">What would supply it: {gap.supply}.</div>{/if}
  </td>
</tr>
