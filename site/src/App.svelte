<script>
  import { onMount } from "svelte";
  import { resolveHash, PLACES, NAV, REFERENCE, OBJECTS, breadcrumb, placeById } from "./lib/routes.js";
  import * as api from "./lib/data.js";
  import { fmtDate, fmtDateTime } from "./lib/format.js";
  import { makeAnnotator } from "./lib/annotate.js";
  import GlossaryTip from "./components/GlossaryTip.svelte";
  import Board from "./components/Board.svelte";
  import PlaceHome from "./components/PlaceHome.svelte";
  import NotBuilt from "./components/NotBuilt.svelte";
  import MapSection from "./components/map/MapSection.svelte";
  import ObjectPage from "./components/object/ObjectPage.svelte";
  import MethodPage from "./components/MethodPage.svelte";
  import RulesPage from "./components/RulesPage.svelte";
  import SourcesPage from "./components/SourcesPage.svelte";
  import ExportPage from "./components/ExportPage.svelte";
  import ForkPage from "./components/ForkPage.svelte";
  import DeskLinks from "./components/DeskLinks.svelte";
  import ReleaseLedger from "./components/ReleaseLedger.svelte";
  import GlossaryPage from "./components/GlossaryPage.svelte";
  import SeriesPanel from "./components/SeriesPanel.svelte";

  const BUILD_ID = typeof __BUILD_ID__ !== "undefined" ? __BUILD_ID__ : "dev";
  const HELP_TEXT = "Every page answers the same seven questions. Read the eight lines. Open any line for the evidence. Words like High compare today with the last 10 years. Nothing here is advice.";

  let route = $state({ kind: "board", path: "", title: "The board", nav: "board" });
  let data = $state(null);
  let error = $state(null);
  let loading = $state(true);
  let series = $state(null);
  let seq = 0;
  let onceScroll = null;

  let menuOpen = $state(false);
  let refOpen = $state(false);
  let searchQ = $state("");
  let searchFocus = $state(false);
  let searchTerms = $state([]);
  let termsLoaded = false;

  let helpClosed = $state(false);
  let pins = $state([]);

  let crumbs = $derived(breadcrumb(route));
  let params = $derived.by(() => Object.fromEntries(new URLSearchParams(route.query || "")));
  let holdNode = $derived(params.node || null);
  let initialTab = $derived(params.tab || "");
  let showHelp = $derived(!helpClosed && (route.kind === "board" || route.kind === "object"));
  let annotate = $derived(data?.glossary ? makeAnnotator(data.glossary.terms) : (s) => String(s ?? ""));
  let generatedAt = $derived(
    data?.board?.generated_at || data?.obj?.generated_at || data?.manifest?.generated_at ||
    data?.sources?.generated_at || data?.graph?.generated_at || data?.rules?.generated_at ||
    data?.releases?.generated_at || data?.glossary?.generated_at || null
  );
  let searchResults = $derived.by(() => {
    const q = searchQ.trim().toLowerCase();
    if (q.length < 2) return [];
    const objs = OBJECTS.filter((o) => o.title.toLowerCase().includes(q))
      .slice(0, 6)
      .map((o) => ({ kind: "Object", label: o.title, href: "#/" + o.path }));
    const terms = searchTerms.filter((t) => (t.label || "").toLowerCase().includes(q))
      .slice(0, 6)
      .map((t) => ({ kind: "Word", label: t.label, href: "#/glossary?q=" + encodeURIComponent(t.label) }));
    return [...objs, ...terms];
  });

  async function ensureTerms() {
    if (termsLoaded) return;
    termsLoaded = true;
    try {
      const g = await api.loadGlossary();
      searchTerms = g.glossary.terms || [];
    } catch { /* search still works for objects */ }
  }

  async function loadRoute(res) {
    const my = ++seq;
    if (onceScroll) { window.removeEventListener("scroll", onceScroll); onceScroll = null; }
    route = res;
    document.title = res.title ? `${res.title} · Lapis` : "Lapis";
    data = null;
    series = null;
    error = null;
    loading = true;
    menuOpen = false;
    refOpen = false;
    if (res.kind === "unknown") {
      loading = false;
      return;
    }
    try {
      let out = {};
      if (res.kind === "board") {
        out = await api.loadBoard();
      } else if (res.kind === "home") {
        out = await api.loadHome();
      } else if (res.kind === "object") {
        const [liveMap, library] = await Promise.all([api.loadLive(), api.loadLibrary()]);
        let entry = liveMap[res.id] || null;
        if (!entry) {
          const idx = await api.loadNotBuilt();
          entry = idx.index.find((o) => o.id === res.id) || null;
        }
        out = { entry, library };
        if (entry && entry.state === "live") {
          const first = await api.loadObjectFirstScreen(res.id);
          out = { ...out, glossary: first.glossary, obj: first.obj };
          // Detail payload (compare tabs and auctions) loads after the first screen,
          // so the first load stays under 300 KB on every route.
          const detail = () => api.loadObjectDetail(res.id).then((det) => {
            if (my === seq && data?.obj) {
              data = {
                ...data,
                obj: { ...data.obj, compare_tabs: det.compare_tabs || [], auctions: det.auctions || [] },
              };
            }
          }).catch(() => {});
          setTimeout(detail, 1500);
          onceScroll = () => { detail(); window.removeEventListener("scroll", onceScroll); };
          window.addEventListener("scroll", onceScroll, { passive: true });
        }
      } else if (res.kind === "reference") {
        if (res.ref === "rules") out = await api.loadRules();
        else if (res.ref === "links") out = await api.loadLinks();
        else if (res.ref === "calendar") out = await api.loadCalendar();
        else if (res.ref === "glossary") out = await api.loadGlossary();
        else if (res.ref === "sources") out = await api.loadSources();
        else if (res.ref === "export") out = await api.loadManifest();
        else out = {};
      } else if (res.kind === "series") {
        const r = await fetch("./data/series.json", { cache: "no-store" });
        if (!r.ok) throw new Error(`series.json returned ${r.status}`);
        const doc = await r.json();
        series = (doc.series || []).find((s) => s.id === res.seriesId) || null;
        out = {};
      }
      if (my !== seq) return;
      data = out;
    } catch (e) {
      if (my !== seq) return;
      error = String(e.message || e);
    }
    loading = false;
  }

  function handleHash() {
    let res = resolveHash(location.hash || "#/");
    if (res.kind === "redirect") {
      history.replaceState(null, "", res.to);
      res = resolveHash(res.to);
    }
    loadRoute(res);
  }

  onMount(() => {
    try { helpClosed = localStorage.getItem("lapis.help.closed") === "1"; } catch { helpClosed = false; }
    try { pins = JSON.parse(localStorage.getItem("lapis.pins") || "[]"); } catch { pins = []; }
    handleHash();
    window.addEventListener("hashchange", handleHash);
    return () => window.removeEventListener("hashchange", handleHash);
  });

  function closeHelp() {
    helpClosed = true;
    try { localStorage.setItem("lapis.help.closed", "1"); } catch { /* private mode */ }
  }

  function isPinned(id) {
    return (pins || []).some((p) => p.id === id);
  }
  function togglePin(entry) {
    if (!entry) return;
    pins = isPinned(entry.id)
      ? pins.filter((p) => p.id !== entry.id)
      : [...pins, { id: entry.id, title: entry.title }];
    try { localStorage.setItem("lapis.pins", JSON.stringify(pins)); } catch { /* private mode */ }
  }

  function closeSearch() {
    searchFocus = false;
    searchQ = "";
  }
</script>

<header class="top">
  <div class="top-inner">
    <a class="brand" href="#/" aria-label="Lapis, board">LAPIS</a>
    <button class="menu-btn" type="button" aria-expanded={menuOpen} aria-controls="main-menu" onclick={() => (menuOpen = !menuOpen)}>
      {menuOpen ? "Close" : "Menu"}
    </button>
    <nav id="main-menu" class="nav {menuOpen ? 'open' : ''}" aria-label="Places">
      {#each NAV as item (item.key)}
        <a href={"#/" + item.path} class={route.nav === item.key ? "on" : ""} onclick={() => (menuOpen = false)}>{item.label}</a>
      {/each}
      <div class="ref-menu">
        <button type="button" aria-expanded={refOpen} onclick={() => (refOpen = !refOpen)}>Reference</button>
        {#if refOpen}
          <div class="ref-list">
            {#each REFERENCE as r (r.key)}
              <a href={"#/" + r.path} onclick={() => { refOpen = false; menuOpen = false; }}>{r.title}</a>
            {/each}
          </div>
        {/if}
      </div>
    </nav>
    <div class="search">
      <input type="search" placeholder="Search objects and words" aria-label="Search objects and words"
             bind:value={searchQ}
             onfocus={() => { searchFocus = true; ensureTerms(); }}
             oninput={() => { searchFocus = true; ensureTerms(); }}
             onkeydown={(e) => { if (e.key === "Escape") closeSearch(); }}
             onfocusout={() => setTimeout(() => (searchFocus = false), 160)} />
      {#if searchFocus && searchQ.trim().length >= 2}
        <div class="search-results" role="listbox" aria-label="Search results">
          {#if searchResults.length}
            {#each searchResults as r (r.kind + r.href)}
              <a href={r.href} onclick={closeSearch}><span class="sr-kind">{r.kind}</span> {r.label}</a>
            {/each}
          {:else}
            <p class="small">No object or word matches.</p>
          {/if}
        </div>
      {/if}
    </div>
  </div>
</header>

<main class="wrap">
  <nav class="pathline" aria-label="Path">
    {#each crumbs as c, i (c.label + i)}
      {#if i > 0}<span class="sep">/</span>{/if}
      {#if c.href}<a href={c.href}>{c.label}</a>{:else}<span>{c.label}</span>{/if}
    {/each}
  </nav>

  {#if showHelp}
    <div class="help-strip" data-help-strip>
      <span>{HELP_TEXT}</span>
      <button type="button" onclick={closeHelp} aria-label="Close help">Close</button>
    </div>
  {/if}

  {#if error}
    <div class="err">This block did not load. The rest of the page is unaffected. {error}</div>
  {:else if loading}
    <div class="strip">Loading...</div>
  {:else if route.kind === "board" && data}
    <Board board={data.board} {pins} library={data.library} />
  {:else if route.kind === "home" && data}
    <PlaceHome place={placeById(route.placeId)} board={data.board} index={data.index} library={data.library} />
  {:else if route.kind === "object" && data}
    {#if data.entry}
      <div class="pin-row">
        <button type="button" class="pin-btn" onclick={() => togglePin(data.entry)} aria-pressed={isPinned(data.entry.id)}>
          {isPinned(data.entry.id) ? "Pinned on this device" : "Pin this object"}
        </button>
      </div>
      {#if data.entry.state === "live" && data.obj}
        <ObjectPage obj={data.obj} seriesMap={{}} library={data.library} {holdNode} {initialTab} />
      {:else}
        {#if data.library?.pages?.[data.entry.id]}
          <MapSection map={data.library.pages[data.entry.id]} library={data.library} {holdNode} />
        {/if}
        <NotBuilt obj={data.entry} />
      {/if}
    {:else}
      <div class="ref-page"><h1>No page here</h1><p>The object record for this address is missing.</p></div>
    {/if}
  {:else if route.kind === "reference" && data}
    {#if route.ref === "method"}
      <MethodPage />
    {:else if route.ref === "rules"}
      <RulesPage rules={data.rules} benchmarks={data.benchmarks} board={data.board} rates={data.rates} />
    {:else if route.ref === "links"}
      <DeskLinks library={data.library} graph={data.graph} />
    {:else if route.ref === "calendar"}
      <ReleaseLedger releases={data.releases} board={data.board} />
    {:else if route.ref === "glossary"}
      <GlossaryPage terms={data.glossary.terms} {annotate} initialQuery={route.query || ""} />
    {:else if route.ref === "sources"}
      <SourcesPage doc={data.sources} />
    {:else if route.ref === "export"}
      <ExportPage manifest={data.manifest} />
    {:else if route.ref === "fork"}
      <ForkPage />
    {/if}
  {:else if route.kind === "series"}
    <SeriesPanel {series} seriesId={route.seriesId} />
  {:else if route.kind === "unknown"}
    <div class="ref-page">
      <h1>No page here</h1>
      <p class="lede">The address {route.path ? "#/" + route.path : ""} does not match a page. Use the menu or the board.</p>
      <ul class="unknown-menu">
        <li><a href="#/">Board</a></li>
        {#each PLACES as p (p.id)}
          <li><a href={p.home}>{p.label}</a></li>
        {/each}
        {#each REFERENCE as r (r.key)}
          <li><a href={"#/" + r.path}>{r.title}</a></li>
        {/each}
      </ul>
    </div>
  {/if}
</main>

<footer class="site-foot">
  <p>
    {#if generatedAt}Data generated at {fmtDateTime(generatedAt)}. {/if}Build {BUILD_ID}.
    <a href="#/sources">Sources and gaps</a> &middot; <a href="#/method">How the desk works</a> &middot;
    Code and docs under the MIT licence. No advice, no forecast.
  </p>
  <p class="claim-note" data-no-claims>
    I lay no claim to the third-party figures, source text or research material used here. Rights remain
    with their publishers. Nothing on this desk is a forecast or a recommendation.
  </p>
</footer>

{#if data?.glossary}
  <GlossaryTip terms={data.glossary.terms} />
{/if}
