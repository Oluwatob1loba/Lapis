<script>
  import { directionWord, kindWord, pagesWithNode } from "../../lib/map_logic.js";

  let {
    library, nodesById, linksById, map, held, focused = null, lineFocus = null,
    push = 0, pushText = "", onHold, onLine, onPush, onHover, readOnly = false,
    empty = "Touch a box to see what it is and what moves it.",
  } = $props();
  let key = $derived(lineFocus || focused || held);
  let node = $derived(key ? nodesById[key] : null);
  let isHeld = $derived(!lineFocus && (!focused || focused === held));
  let edge = $derived(lineFocus ? linksById[lineFocus] : null);
  let also = $derived(library && key ? pagesWithNode(library, key).filter((p) => p.route !== node?.home) : []);

  function incoming(id) {
    return (map.links || []).map((x) => linksById[x]).filter((e) => e && e.to === id);
  }
  function outgoing(id) {
    return (map.links || []).map((x) => linksById[x]).filter((e) => e && e.from === id);
  }
</script>

<aside class="rail" aria-live="polite" aria-label="Explanation card">
  {#if edge}
    <h3>{nodesById[edge.from]?.label} to {nodesById[edge.to]?.label}</h3>
    <p class="v">{edge.sign > 0 ? "They move the same way" : "They move opposite ways"}. {kindWord(edge.kind)}.</p>
    <p>{edge.why}</p>
    <h4>What would prove it wrong</h4>
    <p>{edge.wrong_if}</p>
    {#if edge.can_fool_you}
      <h4>What can fool you</h4>
      <p>{edge.can_fool_you}</p>
    {/if}
    <h4>Delay</h4>
    <p>{edge.lag || "not claimed"}</p>
    <h4>Source</h4>
    {#if edge.reading && edge.reading.length}
      <p>{edge.basis}. {#each edge.reading as r, i}<a href={r[1]} target="_blank" rel="noreferrer">{r[0]}</a>{#if i < edge.reading.length - 1}; {/if}{/each}</p>
    {:else}
      <p>{edge.basis}{edge.claim_ref ? `, claim ${edge.claim_ref}` : ""}. No outside source attached.</p>
    {/if}
  {:else if node}
    <h3>{node.label}</h3>
    <p class="v">{node.value || "No figure yet"}, {node.date || "no date"}</p>
    <p>{node.what}</p>
    <h4>First principle</h4>
    <p>{node.principle}</p>
    {#if isHeld && key === held && !readOnly}
      <div class="push">
        <button type="button" data-push="1" aria-pressed={push === 1} onclick={() => onPush?.(1)}>Suppose it rises</button>
        <button type="button" data-push="-1" aria-pressed={push === -1} onclick={() => onPush?.(-1)}>Suppose it falls</button>
      </div>
      {#if pushText}<p class="pushsay" data-push-say>{pushText}</p>{/if}
    {/if}
    <h4>What moves it</h4>
    <div class="chips">
      {#each incoming(key) as e (e.id)}
        {#if readOnly}
          <span class="rail-chip"><span>{nodesById[e.from]?.label}</span><span>{directionWord(e.sign)}, {kindWord(e.kind)}</span></span>
        {:else}
          <button type="button" class="rail-chip" data-go={e.from} data-line={e.id}
                  onclick={() => onHold?.(e.from)} onmouseenter={() => onHover?.(e.from)}>
            <span>{nodesById[e.from]?.label}</span>
            <span>{directionWord(e.sign)}, {kindWord(e.kind)}</span>
          </button>
        {/if}
      {:else}
        <p>Nothing drawn on this page feeds it.</p>
      {/each}
    </div>
    <h4>What it moves</h4>
    <div class="chips">
      {#each outgoing(key) as e (e.id)}
        {#if readOnly}
          <span class="rail-chip"><span>{nodesById[e.to]?.label}</span><span>{directionWord(e.sign)}, {kindWord(e.kind)}</span></span>
        {:else}
          <button type="button" class="rail-chip" data-go={e.to} data-line={e.id}
                  onclick={() => onHold?.(e.to)} onmouseenter={() => onHover?.(e.to)}>
            <span>{nodesById[e.to]?.label}</span>
            <span>{directionWord(e.sign)}, {kindWord(e.kind)}</span>
          </button>
        {/if}
      {:else}
        <p>Nothing further is drawn on this page.</p>
      {/each}
    </div>
    <h4>How sure</h4>
    <p>{node.sure}</p>
    <h4>Its own page</h4>
    <p><a href={node.href || `${node.home}?node=${key}`} data-own-page>{node.home.replace("#/", "").replaceAll("-", " ")}</a></p>
    {#if also.length}
      <h4>Also on</h4>
      <p>{#each also as p, i}<a href={p.route}>{p.title}</a>{#if i < also.length - 1}; {/if}{/each}</p>
    {/if}
  {:else}
    <p>{empty}</p>
  {/if}
</aside>

<style>
  .rail {
    background: #f5f6fb; color: #1b2845; border-radius: 6px; padding: 18px;
    font-size: 15px; line-height: 1.42; height: 660px; overflow: auto;
  }
  .rail h3 { font-size: 21px; margin-bottom: 2px; line-height: 1.25; }
  .rail .v { font-weight: 600; margin-bottom: 10px; }
  .rail p { margin-bottom: 10px; }
  .rail h4 { margin: 12px 0 5px; font-size: 14px; font-weight: 600; }
  .chips { display: grid; gap: 5px; }
  .rail-chip {
    display: flex; justify-content: space-between; gap: 8px; width: 100%;
    padding: 7px 10px; background: #e0e3f0; color: #1b2845; border-radius: 4px;
    font-size: 14px; line-height: 1.25; min-height: 36px;
  }
  .rail-chip:hover { background: #cfd4e8; }
  .rail-chip span:last-child { white-space: nowrap; color: #515f7b; }
  .push { display: flex; gap: 8px; margin: 12px 0; }
  .push button {
    min-height: 44px; padding: 8px 14px; border-radius: 4px;
    background: #263b6b; color: #fff; font-weight: 500; font-size: 14px; flex: 1;
  }
  .push button[aria-pressed="true"] { background: #cde32a; color: #1b2845; }
  .pushsay { font-size: 14px; background: #edf0f8; padding: 8px 10px; border-radius: 4px; }
  .rail a { color: #4b5e9e; }
</style>
