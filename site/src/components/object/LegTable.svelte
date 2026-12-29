<script>
  import StateBadge from "./StateBadge.svelte";
  import GapRow from "./GapRow.svelte";
  import { fmt, fmtDate, shortName } from "../../lib/format.js";
  import { showTip, hideTip } from "../../lib/tip.svelte.js";
  let { obj, seriesMap = {} } = $props();
  let open = $state(false);
  let partFilter = $state("All");
  let auctionGroup = $state("Nominal");

  let legs = $derived(obj.legs || []);
  let missing = $derived(obj.missing_legs || []);
  let parts = $derived([...new Set(legs.map((l) => l.part))]);
  let short = $derived(obj.part_short || {});
  let shownLegs = $derived(partFilter === "All" ? legs : legs.filter((l) => l.part === partFilter));
  let shownMissing = $derived(partFilter === "All" ? missing : missing.filter((m) => m.part === partFilter));
  let auctions = $derived(obj.auctions || []);
  let groups = $derived(obj.auction_groups || []);
  let shownAuctions = $derived(auctions.filter((a) => (a.auction_group || "Nominal") === auctionGroup).slice(0, 30));
  let activeGroup = $derived(groups.find((g) => g.group === auctionGroup) || null);
  let c = $derived(obj.state_counts || {});

  let fmtVal = (l) => {
    const sid = l.series_id;
    const meta = seriesMap[sid] || {};
    const units = l.units || "";
    const v = l.latest_value;
    if (v === null || v === undefined) return "n/a";
    const isBp = l.display === "bp";
    const isLevel = ["USD million", "USD billion", "thousands", "index", "CNY per USD", "USD per hour"].includes(units);
    const d = isBp ? 0 : units === "index" ? 2 : units === "CNY per USD" ? 3 : 2;
    return fmt(isBp ? v * 100 : v, d) + (isBp ? " bp" : isLevel ? " " + units : "%");
  };
  let stateOf = (l) => l.closed_series ? "closed series" : l.stale ? "late" : l.provisional ? "provisional" : l.status || "live";
  let legTip = (l) => ({
    label: l.leg,
    plain: l.status === "present" ? `As published by ${l.source}.` : "Derived by the desk from other legs.",
    how_to_read: (l.latest_date ? `Latest on ${fmtDate(l.latest_date)}. ` : "") +
      (l.closed_series ? `Closed series, ends ${fmtDate(l.latest_date)}. ${l.closed_note || ""} ` : "") +
      (l.stale ? `Late: ${l.stale_reason || "outside its expected release window"}. ` : "") +
      (l.break_marker ? `Break marker: ${l.break_marker}. ` : ""),
    technical: l.source_url || l.source || ""
  });
</script>

<section class="obj-block" id="leg-table" aria-label="Every leg and provenance">
  <button type="button" class="block-toggle" aria-expanded={open} onclick={() => (open = !open)}>
    <span class="tmark">{open ? "−" : "+"}</span>
    <span>Every leg and provenance</span>
    <span class="small">{c.legs} present or derived, {c.late} late, {c.missing} missing, {c.closed} closed.</span>
  </button>
  {#if open}
    <div class="legbar">
      <button type="button" class={partFilter === "All" ? "ctrl active" : "ctrl"} onclick={() => (partFilter = "All")}>All</button>
      {#each parts as p (p)}
        <button type="button" class={partFilter === p ? "ctrl active" : "ctrl"} onclick={() => (partFilter = p)}>{short[p] || p}</button>
      {/each}
    </div>
    <div class="table-wrap" style="max-height: 480px">
      <table class="data legs">
        <thead>
          <tr><th scope="col">Part</th><th scope="col">Leg</th><th scope="col" class="num">Latest</th><th scope="col">As of</th><th scope="col">Status</th><th scope="col">Provenance and source</th></tr>
        </thead>
        <tbody>
          {#each parts as part (part)}
            {#each shownLegs.filter((l) => l.part === part) as l (l.series_id)}
              <tr>
                <td>{part}</td>
                <td>
                  <button type="button" class="dim-name"
                          onmouseenter={(e) => showTip(legTip(l), e.currentTarget)} onmouseleave={hideTip}
                          onfocus={(e) => showTip(legTip(l), e.currentTarget)} onblur={hideTip}>{l.leg}</button>
                </td>
                <td class="num">{fmtVal(l)}</td>
                <td>{fmtDate(l.latest_date)}</td>
                <td>
                  <StateBadge state={stateOf(l)} note={l.stale_reason || l.closed_note || l.break_marker} />
                </td>
                <td>
                  {#if l.source_url}<a href={l.source_url} target="_blank" rel="noopener">{l.source}</a>{:else}{l.source}{/if}
                  {#if l.parents && l.parents.length}
                    <div class="small">Derived from {l.parents.map((p) => p.leg).join(", ")}.</div>
                  {/if}
                </td>
              </tr>
            {/each}
          {/each}
          {#each shownMissing as m (m.leg)}
            <GapRow gap={m} />
          {/each}
        </tbody>
      </table>
    </div>

    {#if auctions.length}
      <div class="auc-head">
        <h3>Treasury auctions</h3>
        <span class="small">Latest {shownAuctions.length} of {auctions.length} results.</span>
      </div>
      <div class="legbar">
        {#each obj.auction_groups_list || ["Nominal", "Inflation-protected", "Floating"] as g}
          <button type="button" class={auctionGroup === g ? "ctrl active" : "ctrl"} onclick={() => (auctionGroup = g)}>
            {g} ({auctions.filter((a) => (a.auction_group || "Nominal") === g).length})
          </button>
        {/each}
      </div>
      {#if activeGroup}
        <p class="small">
          {activeGroup.group}: {activeGroup.count} auctions. Mean high yield
          {activeGroup.high_yield_mean === null ? "n/a" : fmt(activeGroup.high_yield_mean, 3) + "%"},
          mean bid-to-cover {activeGroup.bid_to_cover_mean === null ? "n/a" : fmt(activeGroup.bid_to_cover_mean, 2)}.
          Averages stay inside this group.
        </p>
      {/if}
      <div class="table-wrap" style="max-height: 360px">
        <table class="data">
          <thead>
            <tr><th scope="col">Auction</th><th scope="col">Security</th><th scope="col" class="num">Bid-to-cover</th><th scope="col" class="num">Dealer share</th><th scope="col" class="num">Indirect share</th><th scope="col" class="num">High yield</th><th scope="col" class="num">Offering, $bn</th></tr>
          </thead>
          <tbody>
            {#each shownAuctions as a}
              <tr>
                <td>{fmtDate(a.auction_date)}</td>
                <td>{a.security_term} {a.security_type}{a.reopening === "Yes" ? " (reopening)" : ""}
                  {#if a.auction_group && a.auction_group !== "Nominal"}<StateBadge state="estimate" note={a.auction_group} />{/if}</td>
                <td class="num">{fmt(a.bid_to_cover, 2)}</td>
                <td class="num">{a.dealer_share === null ? "n/a" : fmt(a.dealer_share * 100, 1) + "%"}</td>
                <td class="num">{a.indirect_share === null ? "n/a" : fmt(a.indirect_share * 100, 1) + "%"}</td>
                <td class="num">{a.high_yield === null ? "n/a" : fmt(a.high_yield, 3)}</td>
                <td class="num">{a.offering_amt === null ? "n/a" : fmt(a.offering_amt / 1e9, 1)}</td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
      <p class="small">{obj.auction_note}</p>
    {/if}
  {/if}
</section>

<style>
  .block-toggle {
    width: 100%; display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap;
    border: 0; border-top: 1px solid var(--line); padding: 10px 0; background: none;
    font: inherit; font-size: 17px; font-weight: 600; color: var(--ink); text-align: left; cursor: pointer;
  }
  .tmark { font-size: 17px; width: 14px; }
  .legbar { display: flex; gap: 4px; flex-wrap: wrap; margin: 8px 0; }
  .ctrl { min-height: 24px; padding: 2px 8px; font-size: 13px; border: 1px solid var(--line); border-radius: 3px; background: var(--bg); color: var(--ink); cursor: pointer; }
  .ctrl.active { border-color: var(--ink); background: #eff1f8; }
  .dim-name { border: 0; background: none; padding: 0; font: inherit; color: var(--ink); text-align: left; cursor: pointer; }
  .auc-head { display: flex; gap: 12px; align-items: baseline; margin-top: 14px; }
  .auc-head h3 { margin: 0; font-size: 15px; }
</style>
