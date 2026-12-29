<script>
  // Eight tiles, four across. Selecting a tile lights the boxes that answer it; selecting again clears it.
  let { lines = [], lights = {}, onTileLight = null } = $props();
  let picked = $state(null);

  function pick(line) {
    const ids = lights[line.id] || [];
    picked = picked === line.id ? null : line.id;
    if (onTileLight) onTileLight(picked ? ids : null);
    if (picked) {
      const el = document.querySelector(".map-band");
      if (el) {
        const still = typeof matchMedia !== "undefined" && matchMedia("(prefers-reduced-motion: reduce)").matches;
        el.scrollIntoView({ behavior: still ? "auto" : "smooth", block: "center" });
      }
    }
  }
</script>

<a class="skip-lines" href="#eight-lines">Skip to the eight lines</a>
<dl class="eight-lines" id="eight-lines">
  {#each lines as line (line.id)}
    <div class="eight-row">
      <dt><h2>{line.question}</h2></dt>
      <dd>
        <button type="button" class="eight-answer" aria-pressed={picked === line.id}
                onclick={() => pick(line)}>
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
    background: var(--ground, #fff);
    color: var(--ink);
    padding: 6px 10px;
    z-index: 30;
  }
  .skip-lines:focus { left: 12px; top: 12px; }
  .eight-lines {
    margin: 18px 0 8px;
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
  }
  .eight-row {
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 14px 14px 12px;
    border: 1px solid #dde1ee;
    border-radius: 6px;
    background: #fff;
    min-width: 0;
  }
  .eight-row h2 {
    margin: 0;
    font-size: 13px;
    font-weight: 600;
    color: var(--ink-2);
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
    width: 100%;
    min-height: 44px;
  }
  .eight-answer:hover, .eight-answer:focus-visible { text-decoration: underline; }
  .eight-answer[aria-pressed="true"] { text-decoration: underline; text-decoration-color: #4b5e9e; text-decoration-thickness: 2px; }
  @media (max-width: 1080px) { .eight-lines { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  @media (max-width: 640px) { .eight-lines { grid-template-columns: 1fr; } }
</style>
