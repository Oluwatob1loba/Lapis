<script>
  import * as Plot from "@observablehq/plot";
  import { COLORS, LABEL_ORDER, polarity } from "../lib/format.js";

  let { tile, width = 500, bench = null } = $props();
  let el = $state();

  $effect(() => {
    if (!el || !tile) return;
    const hist = (tile.history || []).map((d) => ({
      date: new Date(d.as_of + "T00:00:00"),
      label: d.label,
      pol: polarity(d.label),
    }));
    if (!hist.length) {
      el.replaceChildren();
      return;
    }
    const order = (LABEL_ORDER[tile.id] || []).filter(
      (l) => l !== "stale" || hist.some((h) => h.label === "stale")
    );
    const known = new Set(order);
    for (const h of hist) if (!known.has(h.label)) order.push(h.label);

    // Naive benchmark rows under the label rows: repeat last month's label, and always the modal label.
    const benchRows = [];
    let yDomain = order;
    let tickFormat = (d) => d;
    if (bench && bench.modal_label) {
      const modal = bench.modal_label;
      for (let i = 1; i < hist.length; i++) {
        benchRows.push({ date: hist[i].date, y: "__repeat", pol: polarity(hist[i - 1].label) });
      }
      for (const h of hist) {
        benchRows.push({ date: h.date, y: "__always", pol: polarity(modal) });
      }
      yDomain = [...order, "__repeat", "__always"];
      tickFormat = (d) => (d === "__repeat" ? "repeat last" : d === "__always" ? "always " + modal : d);
    }

    const w = Math.max(240, Math.min(width, 620));
    const chart = Plot.plot({
      width: w,
      height: bench ? 142 : 104,
      marginLeft: bench ? 112 : 86,
      marginRight: 10,
      marginTop: 8,
      marginBottom: 22,
      style: { fontSize: "11px", background: "transparent", color: "#6a7280" },
      x: { label: null, ticks: 4, tickFormat: "%b %Y", tickSize: 0 },
      y: { label: null, domain: yDomain, tickFormat, tickSize: 0 },
      color: { domain: ["up", "down", "mid", "none"], range: [COLORS.up, COLORS.down, COLORS.mid, COLORS.none] },
      marks: [
        Plot.lineY(hist, { x: "date", y: "label", step: "end", stroke: "#d3cec2", strokeWidth: 1 }),
        Plot.dot(hist, { x: "date", y: "label", fill: "pol", r: 3.2, stroke: "#fffdf8", strokeWidth: 0.6 }),
        benchRows.length
          ? Plot.dot(benchRows, { x: "date", y: "y", fill: "pol", r: 2.3 })
          : null,
      ],
    });
    el.replaceChildren(chart);
    return () => chart.remove();
  });
</script>

<div class="tile-chart" bind:this={el} aria-label="Label history by month with naive benchmark rows"></div>
