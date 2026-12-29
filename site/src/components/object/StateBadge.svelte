<script>
  // One state vocabulary for every object, cell and row. Text plus a small shape, never colour alone.
  let { state = "live", note = null, detail = null } = $props();
  let label = $derived(
    state === "closed series" ? "closed series" :
    state === "missing" ? "missing" :
    state === "late" || state === "stale" ? "late" :
    state === "provisional" ? "provisional" :
    state === "estimate" ? "estimate" :
    state === "not built" ? "not built" : "live"
  );
</script>

<span class={["state-badge", label, (label === "closed series" || label === "missing") ? "shape-square" : "", (label === "late" || label === "provisional") ? "shape-diamond" : ""].join(" ")}
      title={detail || note || null}>
  {label}
</span>

<style>
  .state-badge {
    display: inline-block;
    padding: 1px 6px;
    border: 1px solid var(--line);
    border-radius: 3px;
    font-size: 13px;
    line-height: 1.4;
    color: var(--ink);
    background: var(--bg);
    white-space: nowrap;
  }
  .state-badge::before {
    content: "●";
    font-size: 13px;
    margin-right: 4px;
    color: var(--ink);
  }
  .state-badge.shape-square::before { content: "■"; }
  .state-badge.shape-diamond::before { content: "◆"; }
</style>
