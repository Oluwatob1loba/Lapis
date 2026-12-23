<script>
  import { LAYER_NAMES } from "../lib/format.js";

  let { terms = [], annotate = (s) => s } = $props();
  let q = $state("");

  let filtered = $derived.by(() => {
    const s = q.trim().toLowerCase();
    if (!s) return terms;
    return terms.filter((t) =>
      [t.label, t.plain, t.how_to_read, t.technical, t.id].some((x) => (x || "").toLowerCase().includes(s))
    );
  });

  let layers = $derived.by(() => {
    const order = Object.keys(LAYER_NAMES);
    const out = [];
    for (const key of order) {
      const list = filtered.filter((t) => t.layer === key);
      if (list.length) out.push({ key, name: LAYER_NAMES[key], list });
    }
    const other = filtered.filter((t) => !order.includes(t.layer));
    if (other.length) out.push({ key: "other", name: "Other", list: other });
    return out;
  });
</script>

<h2 class="sec">Glossary</h2>
<p class="lede">
  {terms.length} terms. Every term carries a plain line, how to read it, the technical definition and its source. In the
  rest of the site, terms with a dotted underline show this card on hover or focus.
</p>

<input class="gsearch" type="search" placeholder="Search terms, for example breakeven, Sahm, steepener" bind:value={q} />

{#each layers as layer}
  <h3 class="sub">{layer.name} ({layer.list.length})</h3>
  {#each layer.list as t}
    <div class="gcard" id={"term-" + t.id}>
      <div class="gl">{t.label} <small>{t.id}</small></div>
      <div class="gp">{t.plain}</div>
      {#if t.how_to_read}
        <div class="gr"><b>How to read it.</b> {@html annotate(t.how_to_read)}</div>
      {/if}
      {#if t.technical}
        <div class="gt">{@html annotate(t.technical)}</div>
      {/if}
      {#if t.source || t.since}
        <div class="gs">{t.source ? "Source: " + t.source : ""}{t.source && t.since ? " · " : ""}{t.since ? "Added " + t.since : ""}</div>
      {/if}
    </div>
  {/each}
{/each}
