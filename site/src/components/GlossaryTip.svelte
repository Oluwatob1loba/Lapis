<script>
  import { onMount } from "svelte";
  import { tip, showTip, hideTip } from "../lib/tip.svelte.js";

  let { terms } = $props();
  let map = $derived(Object.fromEntries((terms || []).map((t) => [t.id, t])));

  onMount(() => {
    function enter(e) {
      const el = e.target && e.target.closest ? e.target.closest(".gterm[data-id]") : null;
      if (!el) return;
      const t = map[el.dataset.id];
      if (t) showTip(t, el);
    }
    function leave(e) {
      const el = e.target && e.target.closest ? e.target.closest(".gterm[data-id]") : null;
      if (el) hideTip();
    }
    function onscroll() {
      hideTip();
    }
    document.addEventListener("mouseover", enter);
    document.addEventListener("mouseout", leave);
    document.addEventListener("focusin", enter);
    document.addEventListener("focusout", leave);
    window.addEventListener("scroll", onscroll, true);
    return () => {
      document.removeEventListener("mouseover", enter);
      document.removeEventListener("mouseout", leave);
      document.removeEventListener("focusin", enter);
      document.removeEventListener("focusout", leave);
      window.removeEventListener("scroll", onscroll, true);
    };
  });
</script>

{#if tip.term}
  <div class="tip" style="left:{tip.x}px; top:{tip.y}px" role="tooltip">
    <div class="t-label">{tip.term.label}</div>
    <div class="t-plain">{tip.term.plain}</div>
    {#if tip.term.how_to_read}
      <div class="t-read">{tip.term.how_to_read}</div>
    {/if}
    {#if tip.term.technical}
      <div class="t-tech">{tip.term.technical}</div>
    {/if}
    {#if tip.term.source}
      <div class="t-src">Source: {tip.term.source}</div>
    {/if}
  </div>
{/if}
