<script>
  import StateBadge from "./StateBadge.svelte";
  import { fmtDate } from "../../lib/format.js";
  let { obj } = $props();
  let c = $derived(obj.state_counts || {});
</script>

<header class="obj-header" id="object-header">
  <div class="obj-path">{obj.place} / {obj.title}</div>
  <h1>{obj.title}</h1>
  <p class="obj-def">{obj.definition}</p>
  <div class="obj-meta">
    <span>Read on {fmtDate(obj.as_of)}. {c.legs} of {c.present} legs present.</span>
    {#if c.late}<StateBadge state="late" detail="Outside its expected release window" />{/if}
    {#if c.missing}<StateBadge state="missing" detail="Named gap, not proxied" />{/if}
    {#if c.closed}<StateBadge state="closed series" />{/if}
    {#if c.provisional}<StateBadge state="provisional" />{/if}
  </div>
</header>
