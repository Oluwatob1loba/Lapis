<script>
  import HorizonRow from "./HorizonRow.svelte";
  import StateBadge from "./StateBadge.svelte";
  import { fmtDate } from "../../lib/format.js";
  import { showTip, hideTip } from "../../lib/tip.svelte.js";
  let { dimensions = [] } = $props();
</script>

<section class="obj-block" id="vector-strip" aria-label="Where it stands and which way it is going">
  <div class="block-head">
    <h2>Where does it stand, and which way is it going?</h2>
    <span class="small">10-year percentile window.</span>
  </div>
  <div class="table-wrap vector-wrap">
    <table class="data vector">
      <thead>
        <tr>
          <th scope="col">Dimension</th>
          <th scope="col">Value</th>
          <th scope="col">Position</th>
          <th scope="col">Word</th>
          <th scope="col" class="num">1m</th>
          <th scope="col" class="num">3m</th>
          <th scope="col" class="num">6m</th>
          <th scope="col" class="num">12m</th>
          <th scope="col">As of</th>
        </tr>
      </thead>
      <tbody>
        {#each dimensions as d (d.key)}
          <tr>
            <th scope="row">
              <button type="button" class="dim-name"
                      onmouseenter={(e) => showTip(d.tip, e.currentTarget)} onmouseleave={hideTip}
                      onfocus={(e) => showTip(d.tip, e.currentTarget)} onblur={hideTip}>{d.label}</button>
            </th>
            <td class="num" data-label="Value">{d.value}</td>
            <td data-label="Position">{d.position}</td>
            <td data-label="Word">
              <span class="state-word">{d.word}</span>
              {#if d.stale}<StateBadge state="late" note={d.stale_reason} /><span class="small">{d.stale_reason}</span>{/if}
              {#if d.provisional}<StateBadge state="provisional" />{/if}
              {#if d.closed_series}<StateBadge state="closed series" />{/if}
            </td>
            <HorizonRow changes={d.changes} />
            <td data-label="As of">{fmtDate(d.as_of)}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
</section>
