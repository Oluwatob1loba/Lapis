<script>
  import * as Plot from "@observablehq/plot";
  import { COLORS, LABEL_ORDER, polarity } from "../lib/format.js";

  let { tile, width = 500 } = $props();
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
    const w = Math.max(240, Math.min(width, 620));
    const chart = Plot.plot({
      width: w,
      height: 104,
      marginLeft: 86,
      marginRight: 10,
      marginTop: 8,
      marginBottom: 22,
      style: { fontSize: "11px", background: "transparent", color: "#6a7280" },
      x: { label: null, ticks: 4, tickFormat: "%b %Y", tickSize: 0 },
      y: { label: null, domain: order, tickFormat: (d) => d, tickSize: 0 },
      color: { domain: ["up", "down", "mid", "none"], range: [COLORS.up, COLORS.down, COLORS.mid, COLORS.none] },
      marks: [
        Plot.lineY(hist, { x: "date", y: "label", step: "end", stroke: "#d3cec2", strokeWidth: 1 }),
        Plot.dot(hist, { x: "date", y: "label", fill: "pol", r: 3.2, stroke: "#fffdf8", strokeWidth: 0.6 }),
      ],
    });
    el.replaceChildren(chart);
    return () => chart.remove();
  });
</script>

<div class="tile-chart" bind:this={el} aria-label="Label history by month"></div>
