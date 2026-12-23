# Visualization and Provenance Specification

Status: R&D draft. This defines what "visual and interactive" means for the desk.

The owner's correction: visual does not mean a pill on a screen. It means using the statistical tools that exist to represent data honestly: histograms, bar charts, contribution charts, line charts with bands, area charts, scatter plots, heatmaps, box plots, small multiples, and the rest. Provenance is the reason. A viewer must be able to see the shape of the data, not just a label that summarizes it.

---

## 1. Principles

1. **Show the distribution, not just the point.** A current value is a dot on a distribution. The histogram and the percentile band are part of the value, not decoration.
2. **Show composition.** A headline number is the sum of parts. Show the parts (contributions, stacked areas, waterfalls).
3. **Show history and regime.** A line without context is noise. Shade regimes, mark releases, show base rates.
4. **Show uncertainty and gaps.** Missing data is a visible gap. Revisions are visible. Estimates are labelled.
5. **Show provenance on every view.** Source, series ID, as-of date, vintage, units, transformation.
6. **One chart answers one question.** No chart without a title that is a question or a claim.
7. **No chart junk.** No 3D, no gradients that encode nothing, no dual axes, no truncated bar axes.
8. **Neutral colour semantics.** State labels use neutral palettes, not buy or sell colours. Colour encodes state, not direction of price.

---

## 2. Chart vocabulary

| Chart | When to use | Example in the desk |
|---|---|---|
| Line chart with regime bands | Time series with historical context and regime shifts. | US core PCE with 2% target and recession bands. |
| Line chart with percentile bands | Show whether current level is normal or extreme. | Nigeria reserves with 10th to 90th percentile band. |
| Stacked area chart | Composition over time. | GDP contributions; TSF components; CPI components over time. |
| Contribution bar chart | Decompose a change into parts. | CPI YoY contributions: food, energy, goods, shelter, services. |
| Diverging bar chart | Rank positive and negative changes. | Sector growth vs prior quarter; revision size by series. |
| Histogram | Distribution of a variable over history, with current value marked. | Real yield history with today marked; inflation distribution. |
| Box plot or strip plot | Compare distributions across countries, sectors, or regimes. | Inflation distributions: US, China, Nigeria. |
| Scatter plot | Relationship between two variables, with time encoded by colour or size. | Real yield vs P/E; credit impulse vs GDP; FX change vs inflation. |
| Heatmap | Many series at once, or a matrix of regimes. | Sector growth heatmap; regime matrix; release calendar density. |
| Small multiples | Same chart across many related series. | 50 CPI components; state growth by sector. |
| Dot plot | Policy path, forecasts vs actuals, country comparisons. | Fed dots; policy rate vs market path. |
| Waterfall | Decompose a change from start to end. | 10y yield change: real, breakeven, term premium. |
| Curve chart | Yield curve or futures curve. | US Treasury curve today vs 1m and 1y ago. |
| Calendar heatmap | Forced flows and releases. | Treasury auctions, FOMC, MPC, DMO issuance, bond maturities. |
| Fan chart or percentile cone | Uncertainty around a path. | Only with a documented method; otherwise show historical percentile bands. |
| Pie chart | Part-to-whole with a few categories only. Use sparingly. | Share of GDP by broad sector, if at all. Prefer stacked bar. |

Rules for specific charts:

- Bar charts start at zero.
- No dual y-axes. Use two stacked panels or indexed series.
- Scatter plots show the sample period and the number of points.
- Histograms show the window used and mark the current value.
- Line charts show the as-of date and release markers.
- Heatmaps include a legend and a neutral scale.
- Percentile bands state the window (e.g. 10 years).

---

## 3. The provenance layer

Every data point and every chart carries a provenance record.

### 3.1 Data point record

- Source name and publisher.
- Series ID and URL.
- Units, seasonal adjustment, and frequency.
- Release date (when the public could know it).
- Retrieval time.
- Vintage (the version of history as of a date).
- Transformation applied (level, YoY, 3m annualized, deflated, etc.).
- Status: observed, derived, estimated, missing, stale.
- Missing reason if missing.

### 3.2 Chart footer

Every chart shows, in small type:

`Source: <publisher>, <series ID> | As of: <date> | Vintage: <date> | Transform: <formula> | Status: <ok / partial / stale / missing>`

If any input is missing or stale, the chart shows it. It does not silently drop the point.

### 3.3 Point-in-time and revisions

- Macro data is revised. The desk stores vintages where available (e.g. ALFRED for US series).
- Where no vintage archive exists, the desk stores snapshots from the day it first fetches, and labels history before that as "latest vintage only".
- A revision view shows the previous release, the new release, and the difference.
- Backtests and historical theses use the vintage that was available at the time. Not the latest.

### 3.4 Derived and estimated values

- Derived values show the formula and the input series. Clicking a derived value opens the inputs.
- Estimated values show the method, the estimation window, and a confidence or uncertainty band where possible.
- No derived value is labelled as observed.

---

## 4. Interaction model

The loop:

1. **Scan.** M0 state board. Each tile shows state label, direction, last change, and a small distribution or sparkline. Not just a pill.
2. **Drill.** Click a tile to open the cockpit panel: the variable, its components, and its history.
3. **Inspect.** Hover shows value, date, and definition. Click opens the variable record.
4. **Compare.** Toggle history windows, percentiles, and cross-country comparisons.
5. **Check provenance.** One click shows source, series ID, vintage, and transformation.
6. **Check calendar.** See what is due and what changed this week.
7. **Write the thesis.** The desk offers a structured thesis card: state, priced-in view, asymmetry, invalidation, horizon. It does not write the thesis for you.

Interaction rules:

- Every visual element has a text equivalent for accessibility and copying.
- Every state label opens the rule and the inputs behind it.
- Every chart can be exported with its provenance footer.
- No auto-generated buy or sell language anywhere.

### 4.1 Rendering and tooltip stack (D39)

The owner asked whether three.js should carry the data presentations and tooltips. The answer is no for the desk's charts, and yes for nothing in v0.

- **Charts stay 2D SVG in Observable Plot.** Every chart in the vocabulary is a 2D statistical chart. SVG keeps text crisp, selectable, printable, and readable by a screen reader. Plot already covers the marks the desk needs.
- **Tooltips are HTML, whatever draws the chart.** A tooltip is a positioned DOM element with text and provenance. A 3D engine would still render it as HTML on top, so three.js adds nothing to tooltips.
- **What three.js would cost.** A WebGL scene of about 600 KB, a camera and raycasting layer for hit testing, blurry text at small sizes, weaker accessibility, and a second rendering model beside Plot. On the owner's integrated GPU and a static site, that is cost without a matching question.
- **When it would earn its place.** One lazy-loaded three.js view, later, for something that is truly 3D: a yield or forward curve surface across time, or a 3D state space. It comes only after the 2D version exists and only if the 2D version fails to answer the question.

Tooltip and interaction layer, built in Svelte over the figure:

| Piece | Rule |
|---|---|
| Hover and focus | A crosshair snaps to the nearest observation. The same content shows on keyboard focus, so the tooltip is not hover-only. |
| Tooltip content | Value, units, date, status (observed, derived, estimated, stale, missing), source, series ID, vintage, and transform. The same record as the chart footer, for one point. |
| Pinning | A click or tap pins the tooltip, so a value can be read, copied, or compared. Touch gets the same content as hover. |
| Linked highlighting | Hovering a date or a series highlights the same date or series in every chart on the panel that shares it. |
| Derived values | A derived point lists its formula and inputs, and clicking opens the inputs. |
| Copy as text | Every tooltip can be copied as one plain line: value, date, units, source, vintage. |
| Performance | Tooltips read from a precomputed array attached to the figure, not from a query per pointer move. |
| Motion | No animation beyond a short fade. Reduced motion is respected. |
| Text equivalent | Every chart keeps a table or caption that carries the same numbers, so nothing lives only in a tooltip. |

### 4.2 Explanations in tooltips (D39, extended 23 December 2026)

The owner's point: the desk carries heavy technical material, and the tooltip is where most readers meet it. A tooltip that shows only a number and a source assumes the reader already knows what the number means. The desk is built so that the owner, or anyone else, can read any tile without prior domain knowledge and still see the exact definition on demand.

Every technical term that appears in a tooltip, an axis label, a state label, or a chart title comes from one glossary file: `config/glossary.yaml`. Each entry has three lines:

| Line | Who it is for | Rule | Example (steepener) |
|---|---|---|---|
| Plain | A reader meeting the term for the first time | One or two short sentences, everyday words. No jargon inside a plain line unless that word is itself a glossary term. No acronyms without expansion. | "The gap between a long interest rate and a short one has widened." |
| How to read | A reader looking at a chart and asking what it means | What a high, low, or move says, what it does not say, and what would change the picture. Two sentences at most. Descriptive, never a forecast. | "A wider gap means the market expects short rates to fall relative to long rates, or wants more pay for holding long bonds. On its own it does not predict a recession." |
| Technical | A reader who wants the exact definition | Formula or exact definition, units, sign convention, the pair or window it applies to, and the source. | "Long yield minus short yield, in basis points. Desk label names the pair (for example 2s10s) and the window. Source: docs/11 section 2." |

Rules for the glossary and the tooltip:

1. **One source, same words everywhere.** Every chart, tile, and glossary page reads the same entry. A term is defined once. A term that means different things in different places gets one entry with a `variants` list keyed by context (for example steepener by curve pair).
2. **Every term is registered.** The build test checks that each term a chart config marks as technical has an entry, and that no entry has a broken cross-reference. An unregistered term fails the test.
3. **Tooltip order: value first, explanation second, definition on demand.** The value line comes first (what, how much, when, status). The plain line and the how-to-read line follow. The technical line and the full provenance record sit behind one click or one expander, so the tooltip stays short at rest.
4. **No wall of text.** At rest a tooltip shows the value, one plain line, and one how-to-read line. If a term needs more, it links to its glossary page.
5. **Descriptive language only.** How-to-read lines say what a reading means and what it does not. They never say buy, sell, or forecast. Regime labels follow rates rule 4 (docs/11 section 6): descriptive, with the typical macro reading marked as hypothesis or association.
6. **Plain lines are tested by reading.** A plain line that contains an undefined technical word, an acronym, or a phrase like "risk premium" without a gloss is rewritten.
7. **Glossary page.** The same file renders as a glossary page grouped by layer (rates and curve, liquidity and policy, growth and inflation, external and FX, Nigeria, commodities, equities and valuation, crypto, statistics). It is the learning surface of the desk and uses the same three lines.
8. **Entries carry provenance.** Each entry lists the source of the definition, the date, and a worked example where one helps. Where the definition is a desk convention rather than a textbook one, the entry says so.
9. **Short labels stay short.** Axis labels and tile labels use the shortest plain name that fits, with the technical term in the tooltip. Example: the axis says "Gap, 10y minus 2y" and the tooltip says "2s10s spread (steepener)".

The seed set of entries lives in `config/glossary.yaml` and grows with each stage. The first entries cover the rates and curve layer adopted in docs/11, because that layer carries the densest vocabulary.

---

## 5. The M0 tile, corrected

The v0.1 sketch used a label pill. That was wrong. A proper tile shows:

- State label in words (e.g. Easing, Sticky, Rising).
- The headline value and its change.
- A sparkline with regime bands, or a percentile strip.
- The distribution of history with the current value marked (small histogram), when space allows.
- As-of date and a stale or missing marker if needed.

The tile is a compressed chart, not a badge.

---

## 6. Visual QA checklist

Before any chart ships:

- Does it answer one question?
- Is the distribution or context visible?
- Is the axis honest (zero for bars, labelled units, no dual axis)?
- Is the as-of date visible?
- Is the source and series ID visible?
- Are missing and stale values shown?
- Is the colour neutral and accessible?
- Can a reader explain what would change the picture?
