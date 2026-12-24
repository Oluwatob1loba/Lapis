# Round 4: US State Rules, Thresholds, and the Checklist

Status: Round 4 SIGNED OFF by the owner on 23 December 2026 ("you have my go ahead"). The owner's earlier "proceed" confirmed D39, D40, and D41 and opened Round 4. This document holds the signed-off Round 4: five US state rules with inputs, features, windows, thresholds, and label maps; the curve classifier and attribution thresholds; the top-five format; the first cockpit; the five method items from docs/09 section 8; the three domain items from docs/10 section 10; and the rates items from docs/11. **READY TO BUILD STAGE 1 (US skeleton).** China and Nigeria are NOT READY.

Short version: five tiles, five deterministic rules, 19 series. Every rule is a small scorecard with published thresholds. No rule is a forecast. Every label opens its inputs and its rule version.

---

## 0. What this round settles

| Item | Where | Status |
|---|---|---|
| Five US tile rules: Growth and slack, Inflation, Policy and liquidity, External, Market pricing | Sections 2 to 6 | Proposed, frozen as version 1.0 |
| Curve regime classifier and rate attribution thresholds | Section 6.3 | Proposed, frozen as version 1.0 |
| Top-five "what matters now" format | Section 7 | Proposed |
| First cockpit: Inflation | Section 8 | Proposed |
| Method 1: state kind per tile | Section 9.1 | All five rules; latent pilot research only |
| Method 2: revision class and vintage source per series | Section 9.2 | Table for all 19 series |
| Method 3: freeze list | Section 9.3 | Five rules, versions, trial rows |
| Method 4: first claim cards and edge rungs | Section 9.4 | 12 edges: 6 identity, 6 hypothesis |
| Method 5: benchmark set and evaluation window | Section 9.5 | Benchmarks, metrics, windows, embargo |
| Domain 1: promotion test frozen | Section 10.1 | Frozen as written in docs/10 section 8.3 |
| Domain 2: release ledger and ragged edge fields | Section 10.2 | Fields and Stage 1 series list |
| Domain 3: scenario register | Section 10.3 | Six named US scenarios with triggers |
| Rates: classifier thresholds, glossary review | Section 11 | Thresholds locked; glossary to 39 terms |

Signed off on 23 December 2026. Stage 1 builds the US skeleton with these rule versions.

---

## 1. How a state is computed

Every state record is produced the same way.

1. **Inputs at a data cutoff.** Take each input series as published at `data_cutoff` (the latest `published_at` among the inputs, at or before `as_of`). Use the vintage rules in section 9.2. No later data.
2. **Features.** Level; 1-month and 3-month change; 3-month annualized momentum; percentile and z-score against a 10-year window ending at `as_of` (or full history if shorter, shown as such); breadth across the rule's inputs.
3. **Score.** Each input scores +1, 0, or -1 against the thresholds in its rule. The score table is the rule.
4. **Label.** The sum maps to a label by the label map. A veto, where one exists, overrides the sum.
5. **Record.** Store the label, rule id, rule version, rule hash, `as_of`, `data_cutoff`, inputs hash, the evidence (each input's value, feature, score), and the `ragged_edge` (last observed period per input). Append-only.

Rules for every tile:

- **Labels are neutral words.** No buy, sell, risk-on, risk-off, or colour. Price colour is separate.
- **No forecast.** A label describes the state at the data cutoff. "Rising" inflation means the gauges say rising now, not that it will keep rising.
- **Thresholds are design choices, not estimates.** They are written into the rule version before the first run. A change makes a new version and a new trial row (docs/09 section 5).
- **Missing inputs are shown.** If an input is missing or stale, the record says so, the score is computed on the inputs present, and breadth shows "n of m". A tile with fewer than half its inputs present is labelled `insufficient`, not guessed.
- **Revisions.** Each state record compares the label on first-release vintages with the label on the latest vintage. If they differ, the record is marked `revision_sensitive` and both labels are shown (docs/09 section 6).
- **Tie rule.** A score sum of 0 is the neutral label. A veto overrides any sum.
- **Rounding.** Thresholds apply to published precision: rates in basis points (1 bp = 0.01 pp), payrolls in thousands, inflation to 0.1 pp.

---

## 2. Tile 1: Growth and slack (S1 and S2)

Inputs: `US.S1.GDP_REAL`, `US.S1.PAYROLLS`, `US.S1.UNRATE`, `US.S2.CLAIMS`.

| Input | Feature | +1 (expanding) | -1 (contracting) | Else |
|---|---|---|---|---|
| Real GDP | 2-quarter average of q/q SAAR | at least 2.0 percent | below 1.0 percent | 0 |
| Payrolls | 3-month average change | at least 100k | below 50k | 0 |
| Unemployment | 3-month change in U3 | at most 0.0 pp (flat or falling) | at least +0.3 pp | 0 |
| Initial claims | 4-week average, percentile vs 10 years | at most 40th | at least 80th | 0 |

Score S = sum of the four scores, range -4 to +4.

Label map:

| Condition | Label |
|---|---|
| Sahm rule at least 0.50 pp (veto) | Contracting |
| S at least +2 | Expanding |
| S at most -2 | Contracting |
| Otherwise | Neutral |

Sahm rule = 3-month average of U3 minus the lowest 3-month average of U3 in the prior 12 months, in pp. It is a veto only: it can force Contracting, it never forces Expanding.

Plain-English rule text for the tile: "Growth and slack is Expanding when at least two of four gauges say activity is strong: GDP above 2 percent, payrolls above 100k a month, unemployment flat or falling, and claims in the low part of their 10-year range. It is Contracting when at least two say weak, or when the Sahm rule has tripped. Otherwise Neutral."

What it does not say: it is not a recession call, and Neutral is a real state, not a missing answer. Breadth is shown as "3 of 4 expanding". Claims is derived-only in v0, so the record stores its percentile, not its level.

---

## 3. Tile 2: Inflation (S3)

Inputs: `US.S3.CPI_CORE`, `US.S3.PCE_CORE`, `US.S6.BREAKEVEN_10Y`.

| Input | Feature | Hot (+1 to rising count) | Cool (+1 to easing count) |
|---|---|---|---|
| Core CPI | 3-month annualized | at least 2.5 percent | at most 2.0 percent |
| Core PCE | 3-month annualized | at least 2.5 percent | at most 2.0 percent |
| 10y breakeven | 3-month change and 10-year percentile | 3-month change at least +0.20 pp, or percentile at least 80 | percentile at most 40 |

A single input can count toward rising or toward easing, never both (the thresholds do not overlap).

Label map:

| Condition | Label |
|---|---|
| Rising count at least 2 | Rising |
| Easing count at least 2 | Easing |
| Otherwise (including a 1 to 1 split) | Sticky |

Plain-English rule text: "Inflation is Rising when at least two of three gauges are hot: core CPI or core PCE running above 2.5 percent over three months, or the 10-year breakeven in the top fifth of its 10-year range or up 0.2 points in three months. It is Easing when at least two are cool: both cores at or below 2.0 percent, or the breakeven in the bottom 40 percent of its range. Otherwise Sticky."

What it does not say: Rising is not a rate-hike forecast; Easing is not a cut forecast. Breakeven includes an inflation risk premium, so it is not a pure expectation. Breadth is shown as "2 of 3 hot".

---

## 4. Tile 3: Policy and liquidity (S4)

Inputs: `US.S4.EFFR`, net liquidity (derived: Fed total assets minus ON RRP minus TGA), and context from `US.S3.PCE_CORE`.

Primary label, policy stance, from the 3-month change in EFFR:

| Condition | Label |
|---|---|
| EFFR 3-month change at least +25 bp | Tightening |
| EFFR 3-month change at most -25 bp | Easing |
| Otherwise | On hold |

Sub-label, liquidity, from the 13-week change in net liquidity, percentile vs its 10-year history:

| Condition | Label |
|---|---|
| Percentile at least 60 | Ample |
| Percentile at most 30 | Tight |
| Otherwise | Neutral |

Context (shown, never part of the label):

- Real policy gap = EFFR minus core PCE y/y. Tight if at least +1.0 pp, loose if at most 0.0 pp, else neutral.
- Priced path = 2y yield minus EFFR. Negative means the market prices cuts over two years, positive means hikes.

Plain-English rule text: "Policy is Tightening when the policy rate has risen at least 25 basis points in the past three months, Easing when it has fallen at least 25, and On hold otherwise. Liquidity is Ample when net liquidity is rising faster than in most of the past 10 years, Tight when falling faster, and Neutral in between. The real policy gap shows whether the policy rate is above or below inflation."

What it does not say: On hold is not a forecast that the next meeting holds. Net liquidity is an approximation (docs/08 section 7.2). The sub-label is shown beside the primary label, never merged into one word.

---

## 5. Tile 4: External (S5)

Inputs: `US.S5.DOLLAR_BROAD`.

| Feature | Condition | Label |
|---|---|---|
| 3-month change | at least +1.5 percent | Strengthening |
| 3-month change | at most -1.5 percent | Weakening |
| Otherwise | | Steady |

Position sub-label: level percentile vs 10 years. High if at least 80, Low if at most 20, else Mid.

Plain-English rule text: "The dollar is Strengthening when the broad dollar index has risen at least 1.5 percent over three months, Weakening when it has fallen at least 1.5 percent, and Steady otherwise. Position says where the level sits in its 10-year range."

Honest note: this tile has one series in v0. It is the thinnest tile and the record says so. Trade balance, current account, TIC flows, and the 10y as a rate differential arrive at Stage 2. Until then the External tile is a dollar read, not an external-sector read.

---

## 6. Tile 5: Market pricing (S6)

Inputs: `US.S6.UST_3M`, `US.S6.UST_2Y`, `US.S6.UST_5Y`, `US.S6.UST_10Y`, `US.S6.UST_30Y`, `US.S6.UST_10Y_REAL`, `US.S6.BREAKEVEN_10Y`, `US.S6.TERM_PREM_10Y`.

### 6.1 Primary label: 10y direction and driver

Window: 63 trading days (about 3 months).

| Condition | Label |
|---|---|
| Change in 10y nominal at least +15 bp | Rising |
| Change in 10y nominal at most -15 bp | Falling |
| Otherwise | Range-bound |

Driver tag, when the label is Rising or Falling: compare the absolute change in the 10y real yield with the absolute change in the 10y breakeven over the same window. If the real change is larger, the tag is "real-led"; otherwise "breakeven-led". Range-bound has no driver tag. This is rates rule 2 (attribution before interpretation) applied to the label.

Label reads as, for example, "Rising, real-led". Evidence stores the three changes in bp.

### 6.2 Context reads on the tile

- Priced path: 2y minus EFFR, in bp.
- Term premium change: 3-month change in `US.S6.TERM_PREM_10Y`, in bp, with model and vintage named (rates rule 3).
- Real 10y percentile vs 10 years.
- Slope vs policy: 10y minus EFFR, in bp.

These are context, not labels. The desk never reads a long yield as a pure policy expectation (rates rule 3).

### 6.3 Curve regime classifier (derived, version 1.0)

Applies to all ten pairs: 3m2s, 3m5s, 3m10s, 3m30s, 2s5s, 2s10s, 2s30s, 5s10s, 5s30s, 10s30s. Window: 63 trading days.

For a pair (short leg s, long leg l):

- Direction axis: mean change = (change in s + change in l) / 2. Bear if at least +10 bp. Bull if at most -10 bp. Otherwise "unchanged".
- Spread axis: change in (l minus s). Steepener if at least +10 bp. Flattener if at most -10 bp. Otherwise "flat".

Label rules, in order:

| Direction | Spread | Label |
|---|---|---|
| Bear or Bull | Steepener or Flattener | Pair plus regime, e.g. "2s10s bear flattener" |
| Unchanged | Steepener or Flattener | Pair plus "steeper, direction mixed" or "flatter, direction mixed" |
| Any | Flat | Pair plus "little changed" |

The label always carries the pair, the two axes, and the spread change in bp (rates rule 1). Different pairs can carry different labels at the same date. The label is descriptive only (rates rule 4).

### 6.4 Plain-English rule text for the tile

"Market pricing says what the market has already moved. Rising or Falling when the 10-year yield has moved at least 15 basis points over three months; the driver says whether the real yield or the inflation expectation did more of the moving. The curve panel names each pair's move with both directions."

---

## 7. Top-five "what matters now" format

A written block above the five tiles. It is never auto-generated from a score.

| Field | Rule |
|---|---|
| `rank` | 1 to 5. One item per tile at most. |
| `headline` | 12 words or fewer, plain words. |
| `tile` | The tile the item refers to. |
| `state_ref` | The `state_record` ids the item cites. Required. |
| `reason` | 60 words or fewer. Must cite the rule version and the inputs. No buy or sell language. |
| `what_would_change_it` | The observable and threshold that retires the item. Required. |
| `expires_at` | A date. Default: the next release of a cited input, or 5 business days, whichever is sooner. |
| `written_by`, `written_at` | Author and timestamp. |
| `rule_version` | The rule version the item relies on. |

Rules: fewer than five items is fine and shown as such. An expired item drops off the block; it stays in the history. Every item must open its state record in one click.

---

## 8. First cockpit: Inflation

Proposed cockpit: `#/us/cockpit/inflation`. Charts, all from series in the 19:

1. Core CPI and core PCE, y/y, line with the 2 percent target line and 3-month annualized as a second small panel.
2. 10y breakeven, line with 10-year percentile band.
3. Real policy gap, line with zero line.
4. Scorecard: the three gauges with hot, cool, or neutral marks, and the breadth count.
5. Ragged edge strip: last observed period per input at the data cutoff.
6. Provenance footer on every chart.

CPI component contributions (food, energy, core goods, shelter, services) are named in docs/02 but are not in the 19 series. They arrive at Stage 2. The cockpit says so rather than drawing an empty panel.

---

## 9. Method items

### 9.1 State kind per tile

All five tiles are rule-based (`state_kind = rule`). No latent regime feeds a board tile in Stage 1. The latent growth regime pilot is a research view only, Stage 2 at the earliest, and its smoothed probabilities are never state records (D25).

### 9.2 Revision class and vintage source per series (19 series)

`revision_class`: `never`, `routine`, `benchmark`, `unknown`. `vintage_mode`: `archive` (provider vintage history) or `snapshot_only` (own vintages from first run). `vintage_source`: provider archive code where one exists.

| # | Series | Revision class | Vintage mode | Vintage source | `published_at` from | Note |
|---|---|---|---|---|---|---|
| 1 | `US.S1.GDP_REAL` | benchmark | archive | `philfed_rtdsm:ROUTPUT` | BEA release date | Annual benchmark revisions. RTDSM vintage date (15th of middle month) is an upper bound. |
| 2 | `US.S1.PAYROLLS` | benchmark | archive | `philfed_rtdsm:EMPLOY` | BLS release date | Verify exact RTDSM definition before use. Annual benchmark revision. |
| 3 | `US.S1.UNRATE` | routine | archive | `philfed_rtdsm:RUC` | BLS release date | Household survey. |
| 4 | `US.S2.CLAIMS` | routine | snapshot_only | own | DOL weekly release date | FRED ICSA is `convenience_readonly`; derived state only, no stored level. |
| 5 | `US.S3.CPI_CORE` | routine | archive | `philfed_rtdsm:PCPIX` | BLS release date | Monthly vintages available (`PCPI`). Seasonal factors revised each February. |
| 6 | `US.S3.PCE_CORE` | routine | archive | `philfed_rtdsm:PCONX` | BEA release date | Annual benchmark revisions. |
| 7 | `US.S4.EFFR` | never | snapshot_only | none needed | NY Fed daily | Policy rate; not revised. |
| 8 | `US.S4.FED_ASSETS` | routine | snapshot_only | own | Fed H.4.1 release date (weekly) | Restated within weeks. |
| 9 | `US.S4.ON_RRP` | routine | snapshot_only | own | NY Fed daily | Restatements possible. |
| 10 | `US.S4.TGA` | routine | snapshot_only | own | Treasury DTS daily | Restated intra-month. |
| 11 | `US.S5.DOLLAR_BROAD` | routine | snapshot_only | own | Fed H.10 release date (weekly) | Index weights revised occasionally. |
| 12 | `US.S6.UST_10Y` | never | snapshot_only | none needed | Treasury daily | Market yield; not revised. |
| 13 | `US.S6.UST_10Y_REAL` | never | snapshot_only | none needed | Treasury daily | Real yield curve. |
| 14 | `US.S6.BREAKEVEN_10Y` | never | derived | derived | same as inputs | Series 12 minus series 13. |
| 15 | `US.S6.TERM_PREM_10Y` | routine | snapshot_only | own | NY Fed ACM monthly | Model-based; changes when the model updates. |
| 16 | `US.S6.UST_3M` | never | snapshot_only | none needed | Treasury daily | New in D41. |
| 17 | `US.S6.UST_2Y` | never | snapshot_only | none needed | Treasury daily | New in D41. |
| 18 | `US.S6.UST_5Y` | never | snapshot_only | none needed | Treasury daily | New in D41. |
| 19 | `US.S6.UST_30Y` | never | snapshot_only | none needed | Treasury daily | New in D41. |

RTDSM terms of use, download format, and exact definitions are verified before Stage 1 stores any RTDSM file. Until then the archive mode is a plan, and snapshot-only vintages start on the first run.

### 9.3 Freeze list

Each rule version is frozen before the first evaluation. A change to any threshold, window, or label map creates a new version and a new `rule_trial` row. Old versions ship with the site.

| Rule id | Version | Inputs | Window | Key thresholds | Label map | Evaluation window | Trial id |
|---|---|---|---|---|---|---|---|
| `US.T1.GROWTH_SLACK` | 1.0 | 4 series (GDP, payrolls, U3, claims) | 2q avg; 3m; 4wk | GDP 2.0 and 1.0; payrolls 100k and 50k; U3 0.0 and +0.3; claims 40th and 80th; Sahm 0.50 | Expanding, Neutral, Contracting | 2010-01 to 2026-11; extended 1995-01 where RTDSM covers | RT-US-001 |
| `US.T2.INFLATION` | 1.0 | 3 series (CPI core, PCE core, breakeven 10y) | 3m ann; 3m change; 10y percentile | cores 2.5 and 2.0; breakeven +0.20 pp or 80th; 40th | Rising, Sticky, Easing | 2010-01 to 2026-11; extended 1995-01 where RTDSM covers | RT-US-002 |
| `US.T3.POLICY_LIQUIDITY` | 1.0 | EFFR, net liquidity, core PCE (context) | 3m; 13wk | EFFR +25 and -25 bp; net liquidity 60th and 30th; gap +1.0 and 0.0 | Tightening, On hold, Easing; Ample, Neutral, Tight | 2010-01 to 2026-11 | RT-US-003 |
| `US.T4.EXTERNAL` | 1.0 | Dollar broad | 3m; 10y percentile | +1.5 and -1.5 percent; 80th and 20th | Strengthening, Steady, Weakening | 2010-01 to 2026-11 | RT-US-004 |
| `US.T5.MARKET_PRICING` | 1.0 | 8 market series | 63 trading days | 10y +15 and -15 bp; driver by larger absolute change | Rising, Falling, Range-bound, plus driver | 2010-01 to 2026-11 | RT-US-005 |
| `US.D1.CURVE_REGIME` | 1.0 | 5 nominal yields | 63 trading days | direction +10 and -10 bp on mean leg; spread +10 and -10 bp | bull, bear, steepener, flattener, mixed, little changed | 2010-01 to 2026-11 | RT-US-006 |

Each trial row is written before the first evaluation with: family (tile), target (the label), rule id and version, config hash, hypothesis (the rule's plain text), sample start and end, vintage policy (section 9.5), break policy (none for US in the window), embargo months, and metrics.

### 9.4 First claim cards and edge rungs (12 edges)

No trial has been run yet, so no edge is above hypothesis except the identities. The "target after trial" column is the rung the edge can reach if the trial passes. No causal claim card is opened in v0: causal needs a design, and no US edge has one yet.

| Edge | From to | Type now | Target after trial | Trial row | Claim card | Note |
|---|---|---|---|---|---|---|
| E01 | EFFR and core PCE y/y to real policy gap | identity | identity | none | none | Arithmetic: gap = EFFR minus core PCE y/y. |
| E02 | Fed assets, ON RRP, TGA to net liquidity | identity | identity | none | none | Arithmetic: assets minus ON RRP minus TGA. |
| E03 | 10y real and 10y breakeven to 10y nominal | identity | identity | none | none | Arithmetic decomposition (rates rule 2). |
| E04 | 2y and 10y to 2s10s spread | identity | identity | none | none | Arithmetic: 10y minus 2y. |
| E05 | 3m and 2y to 3m2s spread | identity | identity | none | none | Arithmetic: 2y minus 3m. |
| E06 | 10y and EFFR to slope vs policy | identity | identity | none | none | Arithmetic: 10y minus EFFR. |
| E07 | EFFR to 2y | hypothesis | association | RT-E01 | `claims/E07.yaml` | Priced policy path; expectations hypothesis is a hypothesis (D33). |
| E08 | 2y to 10y | hypothesis | association | RT-E02 | `claims/E08.yaml` | Expected path share of the long yield; term premium is the remainder. |
| E09 | Payrolls and real GDP to core PCE | hypothesis | association | RT-E03 | `claims/E09.yaml` | Activity to inflation. Confounders: supply shocks, expectations. |
| E10 | Net liquidity to 10y real yield | hypothesis | association | RT-E04 | `claims/E10.yaml` | Liquidity and term premium channel. |
| E11 | Core PCE to 10y breakeven | hypothesis | association | RT-E05 | `claims/E11.yaml` | Expectations channel; breakeven includes a risk premium. |
| E12 | 2s10s slope to recession | hypothesis | hypothesis only | RT-E06 | `claims/E12.yaml` | Descriptive only; never a state rule (rates rule 4). |

Six identity edges need no trial and no claim card. Six hypothesis edges each have a planned trial row and a rung 0 claim card. No causal claim card is opened in v0: causal needs a design, and no US edge has one yet. Oil supply shock to CPI stays a hypothesis until a Kilian decomposition is a series (Stage 4); dollar to core goods inflation is added at Stage 2; term premium to equity discount rates at Stage 5.

**Built on 24 December 2026.** The twelve edges live in `config/graph/edges.yaml` (18 nodes: 13 series or derived series and 5 concepts) and are seeded into `causal_node` and `causal_edge` by `desk/graph.py`. The six hypothesis cards are `config/graph/claims/E07.yaml` to `E12.yaml`; each is hashed (sha256) and states the mechanism, the prediction, what would count against it, the test window with a note on why it starts where it does, the confounders, why it is not called causal yet, and the source. The planned trial rows RT-E01 to RT-E06 are seeded with the card hash, the prediction, and the window from the card (E07 starts 2015-01, E10 starts 2022-04 because the TGA extract starts then). Validation fails on: a causal edge without a full causal card, an association edge without a non-planned trial, a hypothesis edge without a rung 0 card or a seeded trial, an identity edge carrying a card or trial, an unknown endpoint, or an orphan card. The site has an Edges view listing the six cards and the six identity formulas.

### 9.5 Benchmark set and evaluation window

**Forecastable series.** Four benchmarks at each origin: mean, naive (last value), seasonal naive, drift. The best benchmark is the baseline. Metric: MAE and RMSE, with MASE for cross-series comparison. Horizons: 3, 6, and 12 months. A more complex model is kept only if it beats the baseline on rolling-origin evaluation.

**State rules.** Two benchmarks: persistence (the label repeats last month's label) and always-Neutral (the modal label). Reported for each rule: label frequencies, median run length, one-month flip rate, and hit rate (after a label change, the share of times the reference feature moved in the same direction over the next 3 months), against a 50 percent coin-flip baseline. A rule is not tuned to improve these numbers; they are reported as they are.

**Window.** Default evaluation window 2010-01 to 2026-11 (about 200 monthly origins). Extended window 1995-01 to 2026-11 where RTDSM covers the inputs. A 5-year span is reported as sensitivity only, never as the basis for a pass (docs/09 section 6).

**Vintage policy.** Vintage-first replay: every origin uses only data published by that origin. RTDSM vintages for the five covered series; own snapshots for the rest; no latest-vintage evaluation. `data_cutoff` at each origin.

**Embargo.** Overlapping outcome windows are purged: 12 months for a 12-month horizon, 6 for 6, 3 for 3. The trial row records `embargo_months`.

**Multiplicity.** Tests are counted per family (one family per tile). The count is reported with a deflated threshold or a Bonferroni-type adjustment (docs/10 test D). A single p-value is not enough.

---

## 10. Domain items

### 10.1 Promotion test frozen

The test in docs/10 section 8.3 is frozen as written, with no changes:

- Rung 0 hypothesis: mechanism, falsifiable prediction, what would count against it, date range, source. No numbers that look like estimates.
- Rung 1 association: six recorded tests, A pre-registration, B estimand and out-of-sample, C stability, D multiplicity, E confounders, F language. All six pass. Result: `edge_type = association`, `trial_id` set, confidence low, medium, or high from B and C.
- Rung 2 causal: all of Rung 1 plus a claim card and the six design tests (consistency, time zero, exchangeability, positivity, selection, interference) and the falsification checks.
- Demotion: an edge moves down when the sign flips out of sample, stability fails on new data, or a design assumption is contradicted. Recorded in `demotion_note`; the trial row is kept; the edge renders at the lower rung and is never deleted.

### 10.2 Release ledger and ragged edge fields

Release ledger row (append-only, one per release):

| Field | Definition |
|---|---|
| `release_id` | Stable key: series id plus release date plus first value hash. |
| `series_id` | The desk series. |
| `release_date` | Date the agency published. |
| `period_start`, `period_end` | The observation period the release covers. |
| `first_value` | The value as first published. Never edited. |
| `prior_expectation` | The benchmark forecast made at the prior origin (best of the four benchmarks). No survey consensus. |
| `prior_origin_date` | The date of that prior origin. |
| `surprise` | `first_value` minus `prior_expectation`, in series units. |
| `state_dimensions` | Tiles whose rules use this series (e.g. Growth and slack). |
| `revision_of` | Previous `release_id` when the row is a revision. |
| `source`, `snapshot_id` | Publisher and raw snapshot. |
| `notes` | Footnote, preliminary flag, or break. |

Ragged edge record, inside every `state_record.evidence`:

| Field | Definition |
|---|---|
| `as_of`, `data_cutoff` | The state date and the latest `published_at` among its inputs. |
| `inputs` | One entry per input: `series_id`, `last_obs_date`, `age_days`, `freq`, `stale` (true when `age_days` exceeds 1.5 times the typical release lag). |
| `oldest_input_age_days` | Age of the oldest input. |
| `stale_count` | Number of stale inputs. |
| `note` | Free text for known delays. |

Stage 1 series that feed the ledger: all 19 series. Release cadence: BEA GDP (quarterly), BLS payrolls (monthly), BLS CPI (monthly), BEA PCE (monthly), DOL claims (weekly), Fed H.4.1 (weekly), NY Fed EFFR and ON RRP (daily), Treasury DTS TGA (daily), Treasury yield curve (daily, five maturities plus the real curve), Fed H.10 (weekly), NY Fed ACM (monthly). Surprise is recorded for the monthly and quarterly releases first; daily market series get a row only when a value changes.

### 10.3 Scenario register (US module)

Six named scenarios. Each has a written trigger on series in the 19. Scenarios are context for reading the tiles; they are not state rules and they never generate labels.

| Scenario | Trigger (all parts required unless noted) | What it would mean for the tiles |
|---|---|---|
| S1 Inflation re-acceleration | Core PCE 3-month annualized at least 2.5 percent for two consecutive prints, and 10y breakeven up at least 0.30 pp over 3 months | Inflation at Rising; Policy on hold or tightening; real yields up |
| S2 Hard landing | Sahm rule at least 0.50 pp, and payrolls 3-month average below 50k | Growth and slack Contracting; Inflation easing later |
| S3 Soft landing | Core PCE 3-month annualized at most 2.0 percent, and payrolls 3-month average at least 100k for three consecutive months | Inflation Easing; Growth Expanding; Policy Easing |
| S4 Term premium shock | 10y term premium up at least 0.50 pp over 3 months, and 30y yield up at least 50 bp over the same window | Market pricing Rising, breakeven-led or real-led; slope steeper at the long end |
| S5 Dollar shock (two tails) | Squeeze: broad dollar up at least 5 percent over 3 months and 10y real up at least 0.40 pp. Crash: broad dollar down at least 5 percent over 3 months and 10y breakeven up at least 0.50 pp | External Strengthening or Weakening; Market pricing Rising |
| S6 Oil supply shock | Brent up at least 30 percent over 3 months with a Kilian supply-shock reading | Trigger deferred to Stage 4 (oil module). Named now, not armed. |

Named tail scenarios from docs/10 stay in the register: the dollar crash is the second tail of S5; digital dollarisation and stablecoin stress belong to the Nigeria and crypto modules and are recorded there.

---

## 11. Rates items and glossary review

**Classifier thresholds (locked in section 6.3 and 6.1).** Curve regime: 63 trading days; direction cutoff +10 and -10 bp on the mean leg change; spread cutoff +10 and -10 bp; three fallback labels. Market pricing label: 63 trading days; +15 and -15 bp on the 10y nominal; driver by the larger absolute change of real and breakeven.

**Glossary review.** Twelve terms added to `config/glossary.yaml` (27 to 39): percentile, z-score, 3-month annualized, Sahm rule, breadth, persistence benchmark, and the six tile label families (Expanding, Neutral, Contracting; Rising, Sticky, Easing; Tightening, On hold, Easing; Ample, Neutral, Tight; Strengthening, Steady, Weakening; Rising, Falling, Range-bound). Every technical term in the rule texts above has an entry. The build test fails on an unregistered term.

---

## 12. What Stage 1 does next

After sign-off, Stage 1 builds the US skeleton: the 19 series, bitemporal store, the five rule versions in `state_rule`, the daily and monthly pipeline, the M0 board with five tiles, the Inflation cockpit, the top-five block, the release ledger, and the glossary components. The usable gate is: every tile renders from real data with provenance, every label opens its rule and inputs, missing and stale states show, and no rule version changes without a new trial row.

Status: **ROUND 4 SIGNED OFF (23 December 2026). READY TO BUILD STAGE 1. China and Nigeria NOT READY.**
