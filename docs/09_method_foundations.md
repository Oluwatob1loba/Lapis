# Method Foundations: What Changes in the Build

Status: adopted 22 December 2026. The owner supplied six method sources on the recommendation of Claude, with one instruction: do these first, they change how you build. This document records what they change. It amends docs 01, 04, 05, 07 and 08, and sets new requirements for Round 4. No code exists yet, so every change is a design change.

Short version: these sources do not change the scope, the sequence, or the stack. They change what counts as evidence, how a state is defined, how forecasts are judged, how tests are logged, and how the past is replayed.

---

## 0. Sources and extraction status

| # | Source | Files | What it is | Text extracted |
|---|---|---|---|---|
| 1 | Hernan and Robins, Causal Inference: What If (2 Jan 2025) | `hernanrobins_WhatIf_2jan25.pdf` | Causal graphs, exchangeability, positivity, consistency, target trial emulation | Yes. 359 pages. Read ch 1, 3, 6, 7, 8, 22. |
| 2 | Hamilton, Time Series Analysis (1994) | `Time Series Analysis ... .pdf` | Time series theory, Kalman filter, changes in regime | No. Image-only scan, 815 pages. Contents pages read as images. Ch 13 p.372, ch 22 p.677. |
| 3 | Kim and Nelson, State-Space Models with Regime Switching (1999) | `State-Space Models with Regime Switching ... .pdf` | Kalman filter, Markov switching, Kim filter, Gibbs sampling | No. Image-only scan, 310 pages. Contents pages read as images. Ch 3 to 7. |
| 4 | Hyndman and Athanasopoulos, Forecasting: Principles and Practice | `Forecasting Principles and Practice ... .pdf` | Benchmarks, accuracy, rolling-origin evaluation, intervals, ETS, ARIMA, VAR | Yes. 291 pages. Read ch 2, 6, 7, 8, 9. |
| 5 | Lopez de Prado, Advances in Financial Machine Learning (2018) | `Advances in Financial Machine Learning ... .pdf` | Purging, embargo, backtest overfitting, trial accounting, CPCV | Yes. 325 pages. Read ch 7, 11, 12, and the opening of ch 8. |
| 6 | Croushore and Stark, real-time data papers | `1.pdf` (Journal of Econometrics 2001), `wp99-4.pdf`, `frbphi_wp_2001-10.pdf`, `frbphi_wp_2002-03.pdf` | Vintages, revisions, real-time versus latest-available data | Yes. Four text PDFs. Read abstracts, data-set sections, revision sections, conclusions. |

Notes:

- `1.pdf` is the published Journal of Econometrics version of the same study as working paper 99-4. They count as one source, two versions.
- The reading list named five items. All five are present. The Croushore and Stark item arrives as four files. No item is missing, and nothing here blocks Round 4.
- The two scanned books have no text layer. Chapter and section references come from their printed contents pages. Owner decision, 23 December 2026: image-only sources are deferred until OCR is available. No passage from those two books is quoted here and no rule in this document depends on them.
- The Philadelphia Fed Real-Time Data Set page was checked live on 22 December 2026. It exists, it offers a complete vintage history for download, and it is updated at the end of each month. Terms of use were not stated on the page and still need a check before storing files.

---

## 1. The short version

Seven changes:

1. **Causal edges must be earned.** Retire "empirical" as one label. Use four: identity, causal, association, hypothesis. A causal edge needs a claim card with a treatment, a contrast, a time zero, a design, an adjustment set, a positivity check, and a selection note.
2. **Causal graphs are acyclic in time.** Feedback loops are drawn as lagged edges in a time-unrolled graph. A same-period cycle is invalid.
3. **A state is either a rule or an estimated regime.** Rules stay deterministic. Regimes report probabilities, a model version, and a real-time filter. Smoothed probabilities are hindsight and never become state records.
4. **Every forecast needs a benchmark and an interval.** Mean, naive, seasonal naive, and drift come first. A complex model is kept only if it beats the best benchmark on rolling-origin evaluation. No point forecast without an interval.
5. **Every rule or model tried is logged, including failures.** Thresholds are frozen before evaluation. Overlapping outcome windows are purged and embargoed.
6. **US vintages can be backfilled.** The Philadelphia Fed Real-Time Data Set covers several of the 15 US series from November 1965 (D41 later added four curve series: 19 in total; market yields are never revised, so they need no vintage). The "own vintages only" rule is relaxed for covered US series. Every past state read uses only data published by that date, and revision sensitivity is shown.
7. **Stage 1 does not grow.** Still 15 series, five tiles, rules first (D41 later accepted four curve series: 19). One latent regime pilot is a research view, not a board tile.

What is not changing: scope, sequence, stack, FRED and ALFRED policy, the five-tile cap, neutral labels, and no signals.

---

## 2. Causal Inference: What If (Hernan and Robins)

### What the source says, in plain English

- A causal effect compares what happened with what would have happened under a different action. Association alone is not a causal effect (ch 1, pp.3-10).
- An observational comparison can stand in for a randomized trial only under three conditions (ch 3, pp.29-38):
  - **Exchangeability.** Treated and untreated would have had the same average outcome. Conditional on a set L, there are no open backdoor paths between treatment and outcome (ch 3.2, pp.29-31; ch 7.3, p.89).
  - **Positivity.** For every confounder combination in the population, both treatment and comparison are observed. Where there is no variation, there is no estimate (ch 3.3, p.32).
  - **Consistency.** The treatment is a well-defined intervention, and the observed outcome equals the counterfactual outcome under that intervention. Vague treatments such as "obesity" or "tight policy" fail this test until they are made specific (ch 3.4-3.5, pp.33-38).
- Causal diagrams have nodes and arrows. Time flows left to right, and there are no cycles (ch 6.1, p.71; Technical Point 6.1, p.72). Conditioning on a collider, or on a descendant of a collider, opens a path that was blocked (p.77).
- The backdoor criterion says: block every backdoor path from treatment to outcome using variables measured before treatment. Do not adjust for descendants of treatment when the question is the total effect (ch 7, pp.85-101).
- Selection bias arises when the sample is selected on a common effect of treatment and outcome, or on a descendant of one. It can appear even in a randomized experiment (ch 8, pp.103-105).
- Measurement error in confounders or colliders creates bias (ch 9, p.119).
- When a confounder is itself affected by past treatment, ordinary regression adjustment is biased. Time-varying treatments need g-methods (ch 19-21, pp.249-294).
- Target trial emulation gives the design discipline: eligibility criteria, treatment strategies, assignment, time zero, follow-up, outcome, and causal contrast (ch 3.6, p.39; ch 22, p.299). Time zero is when eligibility is met and follow-up starts. Starting follow-up earlier or later biases the result (ch 22.4, p.309).

### What changes in the build

**1. Four edge types replace three.**

| Type | Meaning | What it needs | How it renders |
|---|---|---|---|
| `identity` | Accounting or definitional relation. Not estimated. | Formula or definition. Residual computed where possible. | Solid, heaviest. |
| `causal` | Claim about the effect of a well-defined intervention. | A claim card (below). Estimate and uncertainty where estimated. | Solid, weighted by evidence. |
| `association` | Estimated stable relationship. No causal claim. | Estimation window, sign, lag, stability check, `trial_id`. | Dotted. |
| `hypothesis` | Plausible mechanism, not estimated. | Author and rationale. | Dashed. |

"Empirical" is retired as a single label. It hid the difference between a correlation and an identified effect.

**2. A claim card is required for every causal edge.** Stored as `config/graph/claims/<claim_id>.yaml`, hashed, and referenced by `causal_edge.claim_ref`. Fields:

- `claim_id`, `version`, `status` (proposed, estimated, validated, retired).
- `treatment`: the intervention, made specific. What changes, for whom, by how much, when.
- `outcome`: series ID and horizon (3, 6, or 12 months).
- `contrast`: treatment versus comparison.
- `time_zero`: the decision date, using `published_at`, not `obs_date`.
- `eligibility`: periods or regimes included and excluded.
- `design`: backdoor adjustment, instrument, event study, difference in differences, or none.
- `adjustment_set`: node IDs, pre-treatment only.
- `identification_assumptions`: exchangeability, positivity, consistency, no interference.
- `positivity_check`: result and note.
- `selection_notes`: sample restrictions and selection nodes.
- `estimator`, `estimate`, `uncertainty`, or "not yet estimated".
- `sensitivity`: expected direction and size of unmeasured confounding.
- `trial_id`.

Rule: no card, no causal label. The edge is an association or a hypothesis.

**3. The graph is acyclic in time.** Same-period edges must form a DAG. Feedback loops are represented by lagged edges in a time-unrolled graph (variable at t to variable at t+1). The state map may draw a loop for readability, but the underlying edges carry `lag_value` and `lag_unit`, and identification reasoning runs on the unrolled graph.

**4. An edge cannot run backward in publication time.** If the cause's `published_at` is later than the effect's decision time, the edge is invalid for real-time use. This is the same rule as the vintage cutoff in section 6, applied to the graph.

**5. Selection is a node.** Add `selection` to `causal_node.kind`. Examples: "series exists only from 1990", "vintage archive starts 1965", "claims series is derived-only". Conditioning on availability can open a path. The graph must show it.

**6. Post-treatment controls are blocked.** An adjustment set may contain only variables measured before treatment. Do not adjust for a mediator and still call the result a total effect.

### What this means for the desk

Most macro edges will be associations or hypotheses. That is honest, and it is useful. Causal edges will be few and expensive. Examples that can qualify with a real design: high-frequency monetary policy surprises, oil supply shocks, weather shocks to cocoa. Examples that will not qualify from a correlation: "risk appetite drives EM spreads", "tight policy slows growth" from a regression that controls for current output and inflation.

Tie to the desk's primary question. A state read says what state the environment is in and what would change it. What If adds a discipline to that second half: name the observation, the threshold, and the date by which it would count. That is a falsifiable claim, not a mood.

---

## 3. Regime switching: Hamilton; Kim and Nelson

Extraction note: both books are image-only scans, deferred until OCR is available. The chapter and section numbers below come from the printed contents pages. No text is quoted. The pilot design cites them by chapter only.

### What the sources say, in plain English

- **Hamilton, ch 22, "Modeling Time Series with Changes in Regime" (p.677).** Markov chains (22.2), mixtures of distributions (22.3), and time series models whose parameters change with a regime (22.4). A latent state follows a Markov chain: the chance of the next state depends only on the current state.
- **Hamilton, ch 13, "The Kalman Filter" (p.372).** State-space representation, derivation of the filter, forecasts from the state space, maximum likelihood, smoothing, time-varying parameters.
- **Kim and Nelson.** State-space models and the Kalman filter (ch 3). Markov-switching models (ch 4), including Hamilton's Markov-switching model of business fluctuations (4.4) and a three-state model of the real interest rate (4.5). State-space models with Markov switching and the Kim filter (ch 5): specification (5.1), filter and estimation (5.2), smoothing (5.3), evaluation of the filter and approximate maximum likelihood (5.4). Heteroskedastic disturbances (ch 6). Bayesian estimation by Gibbs sampling (Part II, from ch 7).
- The key distinction for the desk: a **filtered** probability uses only data available at that date. A **smoothed** probability uses the whole sample and is hindsight. The books estimate on a full sample, which is a research view, not a real-time state read.

### What changes in the build

**1. Every state rule declares its kind.** `state_rule.state_kind` is `rule` or `latent`.

- `rule`: a deterministic function of observed data. No estimation. The rule is the model. Most tiles will use this.
- `latent`: an estimated probability model. The output is a probability vector, not a single word.

**2. State records are real-time only.** `state_record.record_kind` is `rule` or `filtered`. A latent record stores in `evidence`:

- `p_regime`: probability of each regime.
- `transition_matrix` and expected duration per regime.
- `log_likelihood`, `model_id`, `model_version`, `estimation_window`, `data_cutoff`.
- The label rule: highest-probability regime, plus a "no clear regime" zone when the maximum probability is below a threshold fixed in Round 4. The probabilities always ship with the label.

**3. Smoothed probabilities never become state records.** They are research output, labelled `hindsight`, and never appear in `states.json` or `board.json`.

**4. Real-time estimation.** For a latent record dated `as_of`, parameters are estimated only on data published by `as_of`, using vintage data. A full-sample fit is a research view and is labelled as such. This is expensive relative to a rule, so it is limited to a pilot.

**5. The pilot.** One two-state Markov-switching model on US growth, using monthly payroll growth or quarterly real GDP growth. It runs as a research view, not on a board tile. Gate before it can appear anywhere on the board: it must beat a no-regime baseline out of sample on real-time data, and its regime probabilities must be stable enough to read (transition probabilities away from 0 and 1, plausible expected durations, no dependence on a single starting value). Record every specification tried in the trial log.

**6. Model fit is not proof of regimes.** Ch 4.3 of Kim and Nelson covers issues specific to these models. The desk treats a regime label as a model output with uncertainty, never as an observed fact.

### What does not change

- The eight state dimensions stay conceptual. The desk does not build an eight-dimensional regime taxonomy.
- Rule-based states stay the default. A regime model is added only where the question is genuinely "which regime are we in" and one series is a credible indicator.

---

## 4. Forecasting: Hyndman and Athanasopoulos

### What the source says, in plain English

- Four simple benchmarks: mean, naive (last value), seasonal naive (same season last year), and drift. They are surprisingly effective and exist to be beaten. If a new method does not beat them, it is not worth using (ch 2/3, pp.38-41).
- Accuracy measures: MAE and RMSE are scale-dependent. Percentage errors fail near zero and assume a meaningful zero. Scaled errors such as MASE allow comparison across series (ch 2/5, pp.46-48).
- Evaluation must mimic real forecasting: a training set, a test set, and a rolling forecasting origin. For h-step forecasts, evaluate h-step errors, not one-step errors (pp.50-52).
- Residual diagnostics: residuals should look like white noise. Check the autocorrelation function and the Ljung-Box test before trusting a model (ch 2/6, pp.52-57).
- Prediction intervals: show 80% and 95% intervals. A point forecast alone hides the uncertainty (ch 2/7, p.57).
- Decomposition: STL and X-12/X-13 for seasonal series. Decomposition describes the data. It does not explain causes (ch 6, pp.145-166).
- Models: exponential smoothing (ch 7), ARIMA (ch 8), dynamic regression and VAR (ch 9.1-9.2), hierarchical reconciliation (ch 9.4).
- Some series should not be forecast by a time-series model at all: policy-set prices and scenario variables.

### What changes in the build

**1. Benchmarks first.** Every forecastable series has four benchmark forecasts computed at each origin: mean, naive, seasonal naive, drift. The best benchmark is the baseline. A more complex model is kept only if it beats that baseline on rolling-origin MAE or RMSE, with MASE reported for cross-series comparison.

**2. Every forecast carries intervals.** 80% and 95%. The uncertainty band on a tile uses the benchmark interval, not a hand-drawn band.

**3. Rolling-origin evaluation at the desk's horizons.** h = 3, 6, and 12 months. Each origin uses only data published by that origin (vintage data, section 6). Report the evaluation window. Short windows are not enough; the real-time data papers show that short spans are vintage-sensitive.

**4. Residual checks gate a model.** No model is trusted until its residuals pass the white-noise checks.

**5. Decomposition is descriptive.** If the desk says "inflation is falling because energy base effects faded", that is a decomposition statement, not a causal claim. Label it as decomposition.

**6. Surprise is measured against a benchmark (Stage 2).** For each release, surprise = first-release value minus the benchmark forecast made at the prior origin. Recorded in the changelog. No survey consensus is needed, and no hindsight is allowed.

**7. Scenario variables are not forecast.** The policy rate, administered prices, and policy-set FX are shown as the current setting, the market-implied path where available, or an explicit scenario. They are not run through ARIMA.

### What does not change

- The desk is not a forecasting product. Forecasts exist to measure surprise and uncertainty. Point forecasts are never presented as facts.

---

## 5. Backtest overfitting and leakage: Lopez de Prado (ch 7, 11, 12)

### What the source says, in plain English

- Standard k-fold cross-validation leaks in finance when labels overlap in time or features are serially correlated. **Purging** removes training observations whose label window overlaps the test window. **Embargo** removes training observations immediately after the test window (ch 7.3-7.4, PDF pp.94-97).
- Leakage diagnostic: if performance keeps improving as the number of folds rises, the test is leaking (PDF p.96).
- Backtest overfitting and selection bias: the more tests run on the same data, the more likely a false discovery. A flawless backtest can still be wrong (ch 11.3, PDF p.130).
- Recommendations: do not backtest until the research is complete; record every backtest so the number of trials is known; deflate metrics by the number of trials; simulate scenarios rather than relying on one historical path (ch 11.5, PDF p.131).
- First Law: backtesting is not a research tool. Second Law: do not research under the influence of a backtest (ch 8.2, PDF p.101; ch 11.5, PDF p.131).
- Walk-forward is the natural historical simulation and reconciles with paper trading, but it tests one path and can be overfit by repeated tuning. Combinatorial purged cross-validation tests multiple paths with purging and embargo (ch 12.1-12.4, PDF pp.138-141).
- Point-in-time leakage examples in the exercises: aligning revised seasonally adjusted data by calendar month; generating a signal from the close and executing at that close; spurious correlation; selecting a calendar month after seeing returns; look-ahead valuation data (PDF p.135).

### What changes in the build

**1. A trial log is mandatory.** New table `rule_trial`, the 13th table. Every threshold, model specification, or edge test evaluated against data gets a row **before** the result is inspected. Fields: `trial_id`, `family`, `target`, `rule_id`, `rule_version`, `config_sha256`, `hypothesis`, `sample_start`, `sample_end`, `vintage_policy`, `embargo_months`, `metrics_json`, `outcome`, `notes`, `created_at`. Failures stay. Nothing is deleted.

**2. Pre-registration.** Rule thresholds and the evaluation window are written into the rule version before the first test. Changing a threshold creates a new rule version and a new trial row. No silent deletion of an old attempt.

**3. Purging and embargo for overlapping outcomes.** For any evaluation with an h-month outcome (3, 6, 12), training labels that overlap the test outcome window are purged, and an embargo of at least h months follows the test window. K-fold without purge is banned.

**4. Walk-forward with vintage data is the default replay.** CPCV is for Stage 6 strategy selection, not for state rules.

**5. Reporting rule.** Any historical hit rate or relationship shows the number of trials, the sample, the vintage policy, the embargo, and whether it is in-sample or out-of-sample. No "it works" claim from an in-sample fit.

**6. No threshold search on the full history.** Round 4 thresholds are set from theory, prior evidence, or a stated convention, then tested once on held-out history. If they fail, that is a result, not a reason to nudge.

### What does not change

- No return backtests in Stage 1. Deflated Sharpe, the probability of backtest overfitting, and CPCV wait for Stage 6.
- The trial log is small: one table with tens of rows, not a research platform.

---

## 6. Real-time data and revisions: Croushore and Stark

### What the papers say, in plain English

- A **vintage** is the data as they stood on a particular date. A **real-time data set** is a collection of vintages (JoE 2001, p.112; WP 99-4, p.1).
- The US data set starts with the November 1965 vintage, dated the 15th of the middle month of each quarter. Each vintage holds observations from 1947:1 to the quarter before the vintage date (JoE 2001, p.114; WP 01-10, p.7). From November 1965 to August 1999 there are 136 vintages (WP 01-10, p.11).
- Interest rates are included for completeness even though they are never revised (WP 02-3, p.6).
- Revisions are not white noise. Benchmark revisions include new source data and definitional changes, such as GNP to GDP in 1992 and the switch to chain weighting in 1996. Five-year average growth rates change across benchmark vintages (JoE 2001, Table 2, pp.117-118; WP 02-3, pp.6-8).
- Real-time versus latest-available data matters. Forecast errors can look deceptively lower with latest data. Inflation forecasts are more sensitive to revisions than output forecasts. Lag length choice changes with the vintage. Short evaluation spans are vintage-sensitive (WP 01-10, abstract and p.25; JoE 2001, p.127).
- Many published results are qualitatively robust across vintages, but some are sensitive (WP 02-3, p.20; WP 99-4, p.33).
- The Philadelphia Fed still publishes the data set, with a complete vintage history and monthly updates (live page, 22 December 2026).

### What changes in the build

**1. Vintage-first replay.** Every state record and every historical claim records `data_cutoff`, the latest `published_at` among its inputs. For a state dated `as_of`, `data_cutoff <= as_of`. Latest-vintage data is for description only. A past state read that used later data is invalid.

**2. US vintage backfill.** The blanket "own vintages only" rule in docs/08 section 4.2a is relaxed for US series covered by the Philadelphia Fed Real-Time Data Set (RTDSM). Mapping to the 15 US series:

| Desk series | RTDSM code | Status |
|---|---|---|
| `US.S1.GDP_REAL` | ROUTPUT | Covered. |
| `US.S1.PAYROLLS` | EMPLOY | Likely covered. Verify the exact definition before use. |
| `US.S1.UNRATE` | RUC | Covered. |
| `US.S2.CLAIMS` | none | Not covered. Own vintages only. |
| `US.S3.CPI_CORE` | PCPIX | Covered. CPI also has monthly vintages (PCPI). |
| `US.S3.PCE_CORE` | PCONX | Covered. |
| `US.S4.EFFR` | none needed | Policy rate; not revised. |
| `US.S4.FED_ASSETS`, `US.S4.ON_RRP`, `US.S4.TGA` | none | Not covered. Own vintages only. |
| `US.S5.DOLLAR_BROAD` | none | Not covered. Own vintages only. |
| `US.S6.UST_10Y`, `US.S6.UST_10Y_REAL`, `US.S6.BREAKEVEN_10Y`, `US.S6.TERM_PREM_10Y` | 10-year bond rate listed in the 2001 paper | Yields are never revised, so no vintage is needed. Verify the current listing if used as a cross-check. Term premium is model-based and not covered. |

So RTDSM covers about five of the fifteen series, all on the Growth and Inflation tiles. That is enough to replay a US historical episode offline for those tiles, at quarterly vintage granularity, with monthly vintages for CPI. The Market pricing and Policy and liquidity tiles rely on market prices and weekly or daily series that are mostly never revised or not covered; they keep own vintages from the first run.

**3. Vintage date is not release date.** RTDSM vintages are dated the 15th of the middle month of the quarter. That date is an upper bound on when the data were available, not the agency release date. Store `vintage_date` separately. Use agency release dates where known. Add `vintage_snapshot` to the `publication_source` values for dates that come from a provider vintage. For as-of queries, using the vintage date is conservative: it can delay knowledge, never advance it.

**4. Revision class per series.** Add `revision_class` to `series`: `never` (market yields), `routine` (monthly data with regular revisions), `benchmark` (GDP, CPI rebasing, definition changes), or `unknown`. For each state record, compare the label computed on the first-release vintage with the label computed on the latest vintage. If they differ, mark the record `revision_sensitive` and show both.

**5. Short-span caution.** No rule or model is judged on a short window. The papers use five-year spans as the cautionary case. Report vintage sensitivity alongside accuracy.

**6. China and Nigeria.** No RTDSM equivalent exists. They keep own vintages from day one, `vintage_mode = snapshot_only`, and no historical real-time claims. This is shown in the interface, not hidden.

### What does not change

- FRED and ALFRED stay ephemeral and are never stored. RTDSM is a separate public source from the Philadelphia Fed, with attribution; terms of use and redistribution still need a check before Stage 1 stores it.
- RTDSM is US only. It does not solve vintages for China, Nigeria, commodities, or crypto.

---

## 7. How the build changes

### 7.1 Schema amendments (docs/08 section 4.2)

| Object | Change |
|---|---|
| `causal_edge` | `edge_type` becomes `identity`, `causal`, `association`, `hypothesis`. Add `claim_ref` (required for causal) and `trial_id` (nullable). Same-period edges must be acyclic; feedback edges carry `lag_value` and `lag_unit`. |
| `causal_node` | `kind` adds `selection`. |
| `state_rule` | Add `state_kind` (`rule` or `latent`) and `model_ref` (nullable, path to the model spec). |
| `state_record` | Add `record_kind` (`rule` or `filtered`) and `data_cutoff`. Evidence for a latent record carries `p_regime`, transition matrix, expected duration, log-likelihood, model version, and estimation window. No `smoothed` record kind. |
| `rule_trial` (new) | The 13th table. Trial log as defined in section 5. |
| `series` | Add `revision_class` (`never`, `routine`, `benchmark`, `unknown`) and `vintage_source` (nullable, for example `philfed_rtdsm:ROUTPUT`). |
| `publication_source` | Add `vintage_snapshot` (the date is the provider's vintage date, an upper bound on availability). |

Table count becomes thirteen tables and three views.

### 7.2 Config and pipeline additions

- `config/graph/claims/<claim_id>.yaml`: claim cards.
- `config/models/<model_id>.yaml`: latent model spec. One pilot model at first.
- `config/benchmarks.toml`: benchmark list by frequency. Default: mean, naive, seasonal naive, drift.
- Pipeline node `benchmark`: computes benchmark forecasts and 80% and 95% intervals at each origin. Stage 1: key series on each tile. Stage 2: all forecastable series.
- Pipeline node `trial`: writes the `rule_trial` row before an evaluation. A rule evaluation without a trial row fails.
- Validation rules: a causal edge without a claim card fails; a latent state record without `p_regime` fails; a `smoothed` state record fails; a forecast without intervals fails; an evaluation with overlapping outcomes and no embargo fails; a state record with `data_cutoff > as_of` fails.

### 7.3 Adopt now versus later

| Stage | What is adopted |
|---|---|
| Round 4 (now) | Assign `state_kind` per tile; assign `revision_class` and `vintage_source` per US series; write the first claim cards; freeze thresholds and evaluation window in rule versions; define the trial log rows for the first rule tests. |
| Stage 1 (US skeleton) | Four edge labels and claim cards for the US graph; rule-based states only; `rule_trial` active; vintage-first replay with RTDSM where covered; naive benchmark band on tile key series; the new validation tests. |
| Stage 2 (after US gate) | Latent regime pilot as a research view; benchmark comparison for all forecastable series; surprise in the changelog. |
| Stage 6 (theses, models) | Purged walk-forward and CPCV; deflated metrics and probability of backtest overfitting; scenario simulation. |
| Never in v0 | A causal effect estimation engine; g-methods; an eight-dimensional regime taxonomy. |

---

## 8. What Round 4 must now answer

Round 4 was already going to lock the five US state rules. Add these five items:

1. **State kind per tile.** Proposal: all five tiles are rule-based in Stage 1. The growth regime model is a research pilot only.
2. **Revision class and vintage source per US series.** Use the RTDSM mapping in section 6. Verify the exact RTDSM series definitions, terms of use, and download format before Stage 1.
3. **Freeze list.** Rule version, thresholds, evaluation window, and trial rows for each rule. No threshold change after the first evaluation without a new version and a new trial.
4. **First claim cards.** List the US graph edges for v0 (aim for twelve or fewer), and label each identity, causal, association, or hypothesis. Causal only where a design exists.
5. **Benchmark set and evaluation window.** Default benchmarks by frequency; minimum evaluation span; horizons 3, 6, and 12 months; vintage policy for each evaluation.

---

## 9. Open items

1. RTDSM terms of use and redistribution status. Check before storing raw files.
2. Exact RTDSM code for payrolls (EMPLOY) and whether its definition matches the desk's nonfarm payroll series.
3. Latent regime threshold for "no clear regime". Set in Round 4 if the pilot proceeds.
4. Whether the growth regime pilot belongs in Stage 1 research or waits until Stage 2.
5. Any further method sources the owner adds later. Nothing in this document depends on them.
