<script>
  // Eight answers as a definition list. Each question is an h2 so a reader can jump by heading.
  let { lines = [], onJump, lights = {}, onTileLight = null } = $props();
  let picked = $state(null);
  function jump(line) {
    if (onTileLight) {
      const ids = lights[line.id] || [];
      picked = picked === line.id ? null : line.id;
      onTileLight(picked ? ids : null);
    }
    if (onJump) { onJump(line.block); return; }
    const el = document.getElementById(line.block);
    if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
  }
</script>

<a class="skip-lines" href="#eight-lines">Skip to the eight lines</a>
<dl class="eight-lines" id="eight-lines">
  {#each lines as line (line.id)}
    <div class="eight-row">
      <dt><h2>{line.question}</h2></dt>
      <dd>
        <button type="button" class="eight-answer" aria-pressed={picked === line.id}
                onclick={() => jump(line)}>
          {line.text}
        </button>
      </dd>
    </div>
  {/each}
</dl>

<style>
  .skip-lines {
    position: absolute;
    left: -9999px;
    top: 0;
    background: var(--bg);
    color: var(--ink);
    padding: 6px 10px;
    z-index: 30;
  }
  .skip-lines:focus {
    left: 12px;
    top: 12px;
  }
  .eight-lines {
    margin: 12px 0 20px;
    border-top: 1px solid var(--line);
  }
  .eight-row {
    display: grid;
    grid-template-columns: 220px 1fr;
    gap: 12px;
    padding: 7px 0;
    border-bottom: 1px solid var(--line);
    align-items: baseline;
  }
  .eight-row h2 {
    margin: 0;
    font-size: 13px;
    font-weight: 600;
    color: var(--ink2);
    line-height: 1.4;
  }
  .eight-row dd { margin: 0; }
  .eight-answer {
    border: 0;
    background: none;
    padding: 0;
    text-align: left;
    font: inherit;
    font-size: 15px;
    line-height: 1.45;
    color: var(--ink);
    cursor: pointer;
    max-width: 75ch;
  }
  .eight-answer:hover, .eight-answer:focus-visible { text-decoration: underline; }
  @media (max-width: 700px) {
    .eight-row { grid-template-columns: 1fr; gap: 2px; padding: 8px 0; }
  }
</style>
