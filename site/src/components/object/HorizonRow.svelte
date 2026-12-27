<script>
  // Four equal-size horizon changes, shared by the vector table and any other horizon row.
  let { changes = [] } = $props();
</script>

{#each changes as c (c.label)}
  <td class="num" data-label={c.label === "1m" ? "1 month" : c.label === "3m" ? "3 months" : c.label === "6m" ? "6 months" : "12 months"}>{c.text}</td>
{/each}
