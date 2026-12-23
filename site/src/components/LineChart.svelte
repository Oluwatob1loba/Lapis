<script>
  import * as Plot from "@observablehq/plot";

  // rows: [{date: Date, value: number, series: string}]
  let {
    rows = [],
    seriesNames = [],
    colors = ["#2f5d8a", "#9c5636", "#6b7280"],
    height = 220,
    width = 520,
    unit = "",
    thresholds = [],
    yLabel = null,
    legend = true,
    digits = 2,
  } = $props();
  let el = $state();

  $effect(() => {
    if (!el) return;
    if (!rows || !rows.length) {
      el.replaceChildren();
      return;
    }
    const w = Math.max(240, Math.min(width, 700));
    const chart = Plot.plot({
      width: w,
      height,
      marginLeft: 46,
      marginRight: 14,
      marginTop: 8,
      marginBottom: legend ? 34 : 26,
      style: { fontSize: "11px", background: "transparent", color: "#6a7280" },
      x: { label: null, ticks: 5 },
      y: { label: yLabel, grid: true, tickFormat: (d) => `${d}${unit}` },
      color: { domain: seriesNames, range: colors, legend },
      marks: [
        Plot.ruleY(thresholds, { stroke: "#b9b3a6", strokeDasharray: "3,3" }),
        Plot.line(rows, { x: "date", y: "value", stroke: "series", strokeWidth: 1.5 }),
        Plot.dot(
          rows.filter((r, i, arr) => arr.findLastIndex((x) => x.series === r.series) === i),
          { x: "date", y: "value", fill: "series", r: 3 }
        ),
      ],
    });
    el.replaceChildren(chart);
    return () => chart.remove();
  });
</script>

<div class="chart" bind:this={el}></div>
