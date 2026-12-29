<script>
  // Step 8c: one tab frame for every object page. The chosen tab lives in the address (?tab=slug).
  import { onMount } from "svelte";
  import * as api from "../../lib/data.js";
  import WhatIfLab from "./WhatIfLab.svelte";
  import CurveEngine from "./CurveEngine.svelte";
  import SplitEngine from "./SplitEngine.svelte";
  import TimeRevisions from "./TimeRevisions.svelte";
  import RulesEngine from "./RulesEngine.svelte";
  import LinksEngine from "./LinksEngine.svelte";
  import DataEngine from "./DataEngine.svelte";
  import EngineEmpty from "./EngineEmpty.svelte";

  let { obj, library = null, initialTab = "" } = $props();

  const SLUG = {
    "What-if lab": "lab",
    "Curve through ten years": "curve",
    "Split": "split",
    "Time and revisions": "time",
    "Rules": "rules",
    "Links": "links",
    "Data": "data",
    "Pairs": "pairs",
    "Timeline": "timeline",
    "Stocks against usual": "stocks",
  };
  const SHORT = {
    "What-if lab": "Move the parts, see the sum",
    "Curve through ten years": "Rates by length of loan, any week",
    "Split": "Which part moved it, and when",
    "Time and revisions": "Ten years, first against latest",
    "Rules": "Where each word flips",
    "Links": "The reasoning, and how it fails",
    "Data": "Every figure and its source",
    "Pairs": "An official count beside an independent one",
    "Timeline": "Before and after each break",
    "Stocks against usual": "This week against past years",
  };
  const SHARED_LEDE = {
    "Rules": "Every word on this page comes from a fixed cut-off. Drag a value to find the point where the word changes. Reads the frozen rule text. Never edits it. Shows the hit rate beside chance.",
    "Links": "Every line on the map, the reasoning behind it, and what would prove it wrong. None has been tested on this desk yet, so none is called a cause.",
    "Data": "Every figure, date, source and state. Search and filter. Missing rows stay, with the reason.",
    "Time and revisions": "Ten years of each figure. First published against latest. Breaks cut the line. Gaps stay gaps.",
  };
  const NEEDS_DATA = new Set(["curve", "split", "time", "rules"]);

  let tabs = $derived((obj.engines || []).map((e) => ({
    ...e,
    slug: SLUG[e.name] || e.name.toLowerCase().replace(/[^a-z0-9]+/g, "-"),
  })));
  let active = $state("");
  let heavy = $state(null);
  let heavyTried = $state(false);
  let heavyError = $state(false);
  let revisions = $state(null);

  $effect(() => {
    if (tabs.length && !tabs.some((t) => t.slug === active)) {
      active = tabs.some((t) => t.slug === initialTab) ? initialTab : tabs[0].slug;
    }
  });
  let activeTab = $derived(tabs.find((t) => t.slug === active) || tabs[0] || null);

  async function ensureHeavy() {
    if (heavy || heavyTried || !api.hasEngineData(obj.id)) return;
    heavyTried = true;
    heavyError = false;
    try {
      heavy = await api.loadEngines(obj.id);
    } catch {
      heavyError = true;
    }
  }

  $effect(() => {
    if (activeTab && NEEDS_DATA.has(activeTab.slug)) ensureHeavy();
  });

  onMount(() => {
    api.loadRevisions().then((r) => (revisions = r)).catch(() => {});
  });

  function setTab(slug, focus = false) {
    active = slug;
    const base = "#/" + String(obj.route || "").replace(/^#\//, "").split("?")[0];
    const url = base + "?tab=" + slug;
    try { history.replaceState(null, "", url); } catch { /* private mode */ }
    if (focus) requestAnimationFrame(() => document.getElementById("t-" + slug)?.focus());
  }

  function onTabKey(e, i) {
    let j = -1;
    if (e.key === "ArrowRight") j = (i + 1) % tabs.length;
    else if (e.key === "ArrowLeft") j = (i - 1 + tabs.length) % tabs.length;
    else if (e.key === "Home") j = 0;
    else if (e.key === "End") j = tabs.length - 1;
    if (j >= 0) {
      e.preventDefault();
      setTab(tabs[j].slug, true);
    }
  }
</script>

{#if tabs.length}
  <section class="engine-band" id="engines" aria-label="Engines">
    <h2 class="eng-title">Engines</h2>
    <div class="tabs" role="tablist" aria-label="Engines">
      {#each tabs as t, i (t.slug)}
        <button type="button" role="tab" id={"t-" + t.slug} aria-controls={"e-" + t.slug}
                aria-selected={activeTab?.slug === t.slug} tabindex={activeTab?.slug === t.slug ? 0 : -1}
                class={activeTab?.slug === t.slug ? "on" : ""}
                onclick={() => setTab(t.slug)} onkeydown={(e) => onTabKey(e, i)}>
          <b>{t.name}</b><span>{SHORT[t.name] || ""}</span>
        </button>
      {/each}
    </div>
    {#if activeTab}
      <div class="engine-panel" role="tabpanel" id={"e-" + activeTab.slug} aria-labelledby={"t-" + activeTab.slug}>
        <p class="eng-lede">{activeTab.does === "shared" ? (SHARED_LEDE[activeTab.name] || "") : activeTab.does}</p>
        {#if activeTab.slug === "lab" && obj.id === "US.OBJ.RATES"}
          <WhatIfLab {obj} />
        {:else if activeTab.slug === "curve" && obj.id === "US.OBJ.RATES"}
          {#if heavy}<CurveEngine data={heavy} {obj} />
          {:else if heavyError}<p class="eng-note">The engine figures did not load. Reload the page to try again.</p>
          {:else}<p class="eng-note">Loading figures...</p>{/if}
        {:else if activeTab.slug === "split" && obj.id === "US.OBJ.RATES"}
          {#if heavy}<SplitEngine data={heavy} {obj} />
          {:else if heavyError}<p class="eng-note">The engine figures did not load. Reload the page to try again.</p>
          {:else}<p class="eng-note">Loading figures...</p>{/if}
        {:else if activeTab.slug === "time"}
          <TimeRevisions {obj} data={heavy} {revisions} />
        {:else if activeTab.slug === "rules"}
          <RulesEngine {obj} data={heavy} />
        {:else if activeTab.slug === "links"}
          <LinksEngine {library} {obj} />
        {:else if activeTab.slug === "data"}
          <DataEngine {obj} />
        {:else}
          <EngineEmpty engine={activeTab} {obj} />
        {/if}
      </div>
    {/if}
  </section>
{/if}

<style>
  .engine-band { background: #e3f1f4; color: var(--ink); border-radius: 6px; padding: 20px 20px 22px; margin-top: 22px; }
  .eng-title { font-size: 26px; font-weight: 600; margin: 0 0 12px; letter-spacing: -0.01em; }
  .tabs { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 8px; }
  .tabs button {
    text-align: left; padding: 12px 13px 13px; border-radius: 5px 5px 0 0; border: 0; border-bottom: 3px solid #c4d8e0;
    background: transparent; color: var(--ink); cursor: pointer; line-height: 1.3; min-height: 64px;
  }
  .tabs button b { display: block; font-size: 16px; font-weight: 600; }
  .tabs button span { font-size: 13px; color: #40546d; }
  .tabs button:hover { border-color: var(--blue); }
  .tabs button.on { background: #12315c; color: #fff; border-color: #cde32a; }
  .tabs button.on span { color: #d3e0ec; }
  .tabs button:focus-visible { outline: 2px solid #1149da; outline-offset: 2px; }
  .engine-panel { background: #fff; border-radius: 0 0 6px 6px; padding: 20px 22px 22px; }
  .eng-lede { margin: 0 0 14px; max-width: 78ch; color: var(--ink-2); }
  .eng-note { font-size: 13px; color: var(--soft, #4a5b70); margin: 10px 0 0; }
  @media (max-width: 1080px) { .tabs { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
  @media (max-width: 640px) { .tabs { grid-template-columns: repeat(2, minmax(0, 1fr)); } .engine-band { padding: 16px 12px; } .engine-panel { padding: 16px 14px; } }
</style>
