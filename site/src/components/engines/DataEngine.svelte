<script>
  // Shared Data engine: every figure, date, source and state, with search and filter.
  import { fmt, fmtDate } from "../../lib/format.js";

  let { obj } = $props();
  let q = $state("");
  let group = $state("");

  function fmtVal(l) {
    const v = l.latest_value;
    if (v === null || v === undefined) return "None";
    const units = l.units || "";
    if (l.display === "bp") return fmt(v * 100, 0) + " bp";
    if (units === "percent") return fmt(v, 2) + "%";
    if (units === "USD million") return "$" + fmt(v / 1e6, 2) + "tn";
    if (units === "USD billion") return "$" + fmt(v / 1e3, 2) + "tn";
    if (units === "thousands") return fmt(v, 0) + "k";
    if (units === "index") return fmt(v, 2);
    if (units === "USD per hour") return "$" + fmt(v, 2);
    if (units === "CNY per USD") return fmt(v, 3);
    return fmt(v, 2) + (units ? " " + units : "");
  }
  function stateOf(l) {
    if (l.closed_series) return "Closed series";
    if (l.stale) return "Late";
    if (l.provisional) return "Provisional";
    if (l.status === "present") return "Present";
    if (l.status === "derived") return "Calculated";
    return l.status || "Present";
  }

  let legs = $derived(obj.legs || []);
  let missing = $derived(obj.missing_legs || []);
  let parts = $derived([...new Set([...legs.map((l) => l.part), ...missing.map((m) => m.part)])]);
  let rows = $derived.by(() => {
    const out = [];
    for (const l of legs) {
      out.push({
        key: l.series_id, part: l.part, leg: l.leg, value: fmtVal(l), date: l.latest_date ? fmtDate(l.latest_date) : "None",
        source: l.source || "No free source", url: l.source_url || "", state: stateOf(l),
        reason: l.stale_reason || l.closed_note || l.break_marker || "", missing: false, sid: l.series_id,
      });
    }
    for (const m of missing) {
      out.push({
        key: "gap-" + m.leg, part: m.part, leg: m.leg, value: "None", date: "None",
        source: "No free source", url: "", state: "Missing", reason: m.reason || "", missing: true, sid: "",
      });
    }
    return out;
  });
  let shown = $derived.by(() => {
    const needle = q.trim().toLowerCase();
    return rows.filter((r) => {
      if (group && r.part !== group) return false;
      if (!needle) return true;
      return `${r.part} ${r.leg} ${r.source} ${r.sid} ${r.state}`.toLowerCase().includes(needle);
    });
  });
  let auctions = $derived(obj.auctions || []);
</script>

<div class="dctl">
  <input type="search" bind:value={q} placeholder="Search figures" aria-label="Search figures" />
  <select bind:value={group} aria-label="Group">
    <option value="">Every group</option>
    {#each parts as p (p)}<option value={p}>{p}</option>{/each}
  </select>
  <span class="small" aria-live="polite">{shown.length} shown of {rows.length}</span>
</div>

<div class="table-wrap">
  <table class="data dtable">
    <thead>
      <tr><th scope="col">Figure</th><th scope="col" class="num">Latest</th><th scope="col">Date</th><th scope="col">Source</th><th scope="col">State</th></tr>
    </thead>
    <tbody>
      {#each shown as r (r.key)}
        <tr class={r.missing ? "missingrow" : ""}>
          <td data-label="Figure"><b>{r.leg}</b><span class="part">{r.part}</span></td>
          <td data-label="Latest" class="num">{r.value}</td>
          <td data-label="Date">{r.date}</td>
          <td data-label="Source">
            {#if r.url}<a href={r.url} target="_blank" rel="noreferrer">{r.source}</a>{:else}{r.source}{/if}
          </td>
          <td data-label="State">
            <span class="state">{r.state}</span>
            {#if r.reason}<span class="reason">{r.reason}</span>{/if}
          </td>
        </tr>
      {/each}
      {#if !shown.length}
        <tr><td colspan="5">Nothing matches. Try a shorter word.</td></tr>
      {/if}
    </tbody>
  </table>
</div>

{#if auctions.length}
  <details class="eng-table">
    <summary>Treasury auctions ({auctions.length})</summary>
    <div class="table-wrap">
      <table class="data">
        <thead>
          <tr><th scope="col">Auction</th><th scope="col">Security</th><th scope="col">Group</th><th scope="col" class="num">Bid-to-cover</th><th scope="col" class="num">Dealer share</th><th scope="col" class="num">Indirect share</th><th scope="col" class="num">High yield</th><th scope="col" class="num">Offering, $bn</th></tr>
        </thead>
        <tbody>
          {#each auctions as a (a.auction_date + a.security_term + a.security_type)}
            <tr>
              <td>{fmtDate(a.auction_date)}</td>
              <td>{a.security_term} {a.security_type}{a.reopening === "Yes" ? " (reopening)" : ""}</td>
              <td>{a.auction_group || "n/a"}</td>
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
    {#if obj.auction_note}<p class="small">{obj.auction_note}</p>{/if}
  </details>
{/if}

<style>
  .dctl { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 0 0 12px; }
  .dctl input, .dctl select { border: 1px solid #b9cfda; border-radius: 4px; padding: 7px 9px; background: #fff; min-height: 38px; }
  .dctl input { min-width: 220px; flex: 1 1 220px; max-width: 340px; }
  .dtable { width: 100%; }
  .dtable td b { font-weight: 600; }
  .dtable .part { display: block; font-size: 13px; color: var(--soft, #4a5b70); }
  .dtable .state { font-weight: 600; }
  .dtable .reason { display: block; font-size: 13px; color: var(--soft, #4a5b70); margin-top: 2px; }
  .missingrow td { background: var(--panel-2); }
  .small { font-size: 13px; color: var(--soft, #4a5b70); }
  .eng-table { margin-top: 14px; font-size: 14px; }
  .eng-table summary { cursor: pointer; color: var(--blue); }
  .eng-table .table-wrap { max-height: 360px; margin-top: 8px; }
  a { color: var(--blue); }
  @media (max-width: 640px) {
    .dtable thead { display: none; }
    .dtable tr { display: block; border-bottom: 1px solid #d5e3ea; padding: 8px 0; }
    .dtable td { display: grid; grid-template-columns: 84px minmax(0, 1fr); gap: 8px; border: 0; padding: 3px 0; }
    .dtable td::before { content: attr(data-label); font-size: 13px; color: var(--soft, #4a5b70); }
    .dtable td:first-child::before { content: "Figure"; }
  }
</style>
