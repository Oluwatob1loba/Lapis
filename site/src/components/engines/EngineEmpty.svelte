<script>
  // An engine with no data or not yet built shows its name and a plain state line, never an empty chart.
  let { engine, obj = null } = $props();
  let stateLine = $derived(
    engine.opens_when
      ? `Opens when ${engine.opens_when} is stored.`
      : (obj && (obj.legs || []).length
        ? "Not built yet. It arrives with the next step for this page. No figure is invented here."
        : "Opens when the figures for this page are stored.")
  );
</script>

<div class="engine-empty">
  <p><b>{engine.name}.</b> {engine.does === "shared" ? "" : engine.does}</p>
  <p class="small">{stateLine}</p>
</div>

<style>
  .engine-empty { padding: 18px 0 6px; max-width: 68ch; }
  .engine-empty p { margin: 0 0 8px; }
  .engine-empty .small { font-size: 13px; color: var(--soft); }
</style>
