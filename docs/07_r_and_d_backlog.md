# R&D Backlog and Open Questions

Status: living document. The whole-desk problem definition is v1.0 (`docs/00_problem_definition_v1.md`, 24 December 2026). The US module is built and live. China is defined and ready to build.

---

## Completed

### Round 1 (22 December 2026, morning)

- Stage 0 brief v0.1: scope, causal stack, gaps, dashboard concept, decisions D1 to D9.

### Round 2 (22 December 2026, later)

- Owner corrections recorded: statistical visualization, crypto fundamental layer, Nigeria oil correction, cocoa required, country-separated macro sequence, graph engineering undercurrent, documentation, neutral labels.
- State Variable Framework v1: docs/02.
- Visualization and provenance spec: docs/03.
- Graph engineering notes: docs/04.
- Book foundations: docs/05.
- Adversarial review: docs/06.
- Decisions log D1 to D13: docs/01.

### Round 3 (22 December 2026, evening)

- Owner directives: build from scratch; publish online; no literal review label; US -> China -> Nigeria; stop rule deferred; state awareness, not asset lock-in.
- Adversarial review resolved (12 findings): docs/06. Stop rule deferred. Primary question fixed: what state is the environment in, and what would change it?
- Stack decided: Python 3.14 + uv; SQLite system of record; raw gzip snapshots; own `desk` CLI; Vite + Svelte 5 + Observable Plot; pytest + Playwright; GitHub Pages. Docs/08.
- Data model: 12 tables, 3 views; bitemporal observations; frozen state evidence; typed causal edges; deterministic JSON export.
- Licensing: primary agencies as system of record; FRED and ALFRED ephemeral only; DBnomics per-provider licence gate; zero FRED levels in public repo; NOTICE.md.
- Verified source access for US, China, Nigeria, cocoa, oil, crypto: research/source_access_verified.md.
- First US slice: 15 series, 5 board tiles, 2 derived measures (net liquidity, real policy gap); the 10y breakeven is series 14. Claims uses FRED ICSA as `convenience_readonly` (ephemeral, derived state only); a DOL PDF parser is optional later.
- Decisions D14 to D22 recorded in docs/01.

### Round 3.5: Method layer (22 December 2026, night)

- Owner supplied six method sources on Claude's recommendation: Hernan and Robins (What If); Hamilton; Kim and Nelson; Hyndman and Athanasopoulos; Lopez de Prado (ch 7, 11, 12); Croushore and Stark (four real-time data papers). Instruction: do these first, they change how you build.
- Method foundations written: docs/09. Seven changes: earned causal edges, acyclic time-unrolled graph, rule versus latent state, benchmark and interval discipline, trial log and purge/embargo, US vintage backfill via RTDSM, no Stage 1 scope growth.
- Schema amended: 13th table `rule_trial`; four edge types; state kind and record kind; data cutoff; revision class; vintage source. Docs 01, 02, 04, 05, 08 updated.
- Decisions D23 to D28 recorded in docs/01.
- Visual summary: 02_method_layer.html.

### Round 3.6: Domain sources (22 December 2026, night)

- Owner supplied the rest of Claude's reading list: 19 PDFs and 3 official URLs covering China, the US and the dollar, Nigeria and emerging-market external constraints, commodities, equities, and crypto. Files: Naughton 2007 and 2018; Pettis; Ilmanen; Biggs, Mayer and Pick; Reinhart and Rogoff; Obstfeld and Rogoff; Eichengreen; Pozsar Global Money Notes; Geman; three Kilian papers; Damodaran; Burniske and Tatar; Narayanan et al.; BIS Annual Economic Report 2026; BIS WP 1363; BIS Papers 170; World Bank NDU; CBN MPC; ICCO Quarterly Bulletin.
- Domain foundations written: docs/10. Nine changes: evidence ladder with promotion and demotion tests; China credit as a flow plus saving-investment identity; Nigeria structural break register; release ledger and ragged edge; break-even is not a forecast; oil is three shocks; currency-consistent valuation; stablecoins as a Nigeria FX channel; Stage 1 does not grow.
- The three gaps Claude named are answered in docs/10 section 8: nowcasting (Giannone, Reichlin and Small), Nigeria structural breaks (Hamilton ch 22 and ch 13.7-13.8), and the upgrade test from hypothesis to association to causal (Hernan and Robins).
- Schema amended: edge promotion columns; series break ids; trial break policy; provisional flag in state evidence; break and scenario config. Still 13 tables, 3 views.
- Decisions D29 to D37 recorded in docs/01.
- Verified live: World Bank NDU (biannual, latest 8 October 2026), CBN MPC (304th to 308th meeting in 2026), ICCO Quarterly Bulletin (February, May, August, November; data from 1960), NBS home page (GDP and CPI rebasing completed 2025; CPI base 2024 = 100).
- Visual summary: 03_domain_sources.html.

### Round 3.7: Corpus index and open items (23 December 2026)

- Corpus index created: research/corpus_index.md lists every shared source with status and destination.
- Global Flows link list parsed from the docx: 474 entries, 394 unique links, 19 sections. Map in research/globalflows_links.md and .csv.
- Evidence ladder clarified: causal enters at rung 0 as hypothesis; the ladder ranks what a claim can support, not the order of discovery.
- Kilian and Hamilton joint paper: list error, not a gap. Image-only sources deferred until OCR.
- D38 (no carry read on the US Market pricing tile), D39 (tooltip stack, no three.js in v0), D40 (Nigeria and licence defaults) recorded.
- Tooltip stack table added: docs/03 section 4.1.

### Round 3.8: Global Flows read and rates layer (23 December 2026)

- Both PDFs read in full: NBS GDP rebasing (figures verified, docs/10 section 4) and Giannone, Reichlin and Small, JME 55 (2008) (notes in docs/10 section 8.1).
- Every Global Flows link attempted: 127 HTML and 21 PDF captured; 233 blocked; 191 resolved through OpenAlex; 339 of 394 identified. Per-link outcome in research/globalflows_resolved.csv.
- Rates layer adopted in docs/11: four blocks, ten curve pairs, four curve regimes, risk curve map, cross-currency basis. Six rates rules added.
- Tooltip explanations added: docs/03 section 4.2 and config/glossary.yaml (27 seed terms, three lines each).
- D41 proposed: full curve set on the US Market pricing tile (3m, 2y, 5y, 30y; 15 to 19 series).

---

## Round 4: US state rules (signed off 23 December 2026)

Drafted in docs/12 (visual summary 05_round4_state_rules.html): five tile rules with thresholds and label maps, the curve classifier, the five method items, the three domain items, and the rates items. The items below are the scope it answers.

1. Five board tile definitions: Growth and slack, Inflation, Policy and liquidity, External, Market pricing.
2. For each tile: inputs, features (level, 1m and 3m change, 3m annualized momentum, percentile, z-score, breadth), window, thresholds, label mapping, plain-English rule text, and state kind (rule or latent; proposal: all rules in Stage 1).
3. Top-five "what matters now" format: fields, who writes it, expiry, refresh cadence.
4. First cockpit choice (proposed: Inflation) and its chart set.
5. Confirm the claims adapter: FRED ICSA as `convenience_readonly` (derived state only). The DOL PDF parser stays an optional later replacement.
6. Method items from docs/09 section 8: revision class and vintage source per US series; freeze list (rule version, thresholds, evaluation window, trial rows); first claim cards for the US graph (12 edges or fewer); benchmark set and evaluation window.
7. Domain items from docs/10 section 10: freeze the edge promotion test and assign a rung to the first twelve US edges; define the release ledger fields and ragged-edge display; confirm the scenario register for the US module.
8. Owner sign-off on the rules, the method layer, the domain layer, and the stack.
9. Rates layer (docs/11): if D41 is accepted, add the four curve series and lock the regime classifier thresholds (window, basis-point cutoff per pair); confirm the first glossary terms and the glossary page grouping; check that every technical term in the five tile rules has a glossary entry.

## Stage 1: US skeleton build

**Built and running locally on 23 December 2026. Usable gate met locally. Deployed to GitHub Pages on 23 December 2026. Follow-ups built on 24 December 2026: naive benchmark report and benchmark rows on the tiles; transmission graph with twelve edges and six rung 0 claim cards. Still open: RTDSM backfill, revision-sensitivity comparison, primary adapters for claims, Fed assets and broad dollar, golden values, formal Playwright suite.**

Built on 23 December 2026:
- Python package `desk`: `schema.sql` (13 tables, 3 views), `config.py`, `store.py` (gzip snapshots by sha256, bitemporal observation PK), `adapters.py` (Treasury CSV nominal and real, NY Fed EFFR and ON RRP, Treasury DTS TGA, BLS v2 in 10-year windows, BEA optional, FRED convenience read as ephemeral), `derive.py` (breakeven, net liquidity, claims percentile, dollar 3-month change and percentile), `rules.py` (five tile rules plus the curve classifier, version 1.0, freeze check), `ledger.py` (release ledger with best-of-four benchmark), `export.py`, `pipeline.py`, `cli.py` (`desk init|fetch|derive|rules|export|build`).
- 22 series registered (19 core plus 3 derived features). All 19 core series present (real GDP and core PCE through `BEA_API_KEY` in the local `.env`). The 10y ACM term premium is live (NY Fed xls, sheet ACM Daily, column ACMTP10, 16,344 daily rows, latest 21 December 2026 at 0.653 percent). The raw level of the ephemeral FRED convenience series (claims, Fed assets, broad dollar) is never stored; only derived state is stored.
- 1,022 state records at rule version 1.0 (monthly dates from 2010-01-31 to 2026-12-23, five rules; history start moved from 2022 to 2010 on 24 December 2026). Six trial rows RT-US-001 to RT-US-006 written before the first evaluation; RT-US-001 to RT-US-005 are now `evaluated` with the benchmark report in `metrics_json`, RT-US-006 (curve regime) stays `planned`.
- Release ledger: 4,529 rows in `data/release_ledger.jsonl`, latest 400 exported to the site.
- Site: Vite + Svelte 5 + Observable Plot. Views: Board (top five, five tiles with label history dot strip, inputs table, provenance, rule panel), Inflation cockpit, Rates and curve, Releases, Glossary. Tooltip layer reads `config/glossary.yaml`.
- Tests: 33 pytest tests pass (rules, curve classifier, store round trip, freeze check, stale state, glossary, registry, ephemeral writes nothing, snapshot redacts query and key, snapshot prune keeps newest, export contract, no state record with data_cutoff after as_of; benchmark tests: persistence/modal/runs, hit rate, stale and incomplete months, trial row written, frozen rule raises even after evaluation, redaction of the BEA key; graph tests: twelve edges valid, six complete rung 0 cards, identity edges carry no card, causal without card fails, causal with a hypothesis card fails, association needs a non-planned trial, hypothesis needs card and seeded trial, unknown endpoint fails, orphan card fails, seed writes nodes, edges and planned trials, export contract).
- Usable gate check: every tile renders from real data with provenance (yes); every label opens its rule and inputs (yes, rule panel); missing inputs show on the tile and in the rule panel (yes); stale state implemented in the pipeline and shown on the tile, unit-tested (yes); a rule change without a trial row raises an error (yes, tested).

Original Stage 1 checklist, with status:
- Repo scaffold, `desk doctor`, fetch adapters, store with policy enforcement, redaction, fetch budget, unit checks. Partial: adapters, store policy, redaction (URLs stored without query) done; `desk doctor`, fetch budget table seeding, unit checks pending.
- 19 series, bitemporal store, provenance footer, five tiles with rules, top-five layer, M0 board, one cockpit, missing and stale states. Done.
- `rule_trial` log active before the first rule test; claim cards for US graph edges; RTDSM backfill where terms and coverage are verified; naive benchmark bands on tile key series; revision-sensitivity comparison for state labels. Partial: trial rows done and first benchmark report recorded; benchmark rows on the tiles done (24 December 2026); claim cards for the twelve edges done (24 December 2026, six rung 0 cards E07 to E12, no causal card); RTDSM backfill and revision-sensitivity comparison pending.
- Release ledger fields and ragged-edge display; edge promotion columns; break register schema. Partial: release ledger and ragged edge done; edge rows and break register pending.
- Tests: invariants, as-of query, golden values, export contract, guard tests (ephemeral writes nothing, no `api_key=` leaks, no causal edge without a claim card, no state record with `data_cutoff > as_of`, no smoothed state record, no forecast without intervals), three Playwright smoke tests. Partial: 33 pytest tests including the ephemeral-writes-nothing guard, the snapshot redaction guard, the export contract, the future-cutoff guard, the benchmark contract and the graph ladder guards (no causal edge without a card, no association edge without an evaluated trial, no orphan card); golden values file and Playwright suite pending.
- Local serve and GitHub Pages deploy. Done: Pages live at https://oluwatob1loba.github.io/Lapis/ since 23 December 2026.
- Pass the usable gate before Stage 2. Gate met locally; Stage 2 waits for owner go.

Notes from 23 December 2026 afternoon (owner sources and questions):
- ICCO order form and Terms and Conditions read in full: subscription prices and licence recorded in research/source_access_verified.md and docs/10 section 11. Default stays citation-only until the owner decides on a subscription.
- Nairarates.ng checked live: WordPress aggregator, no terms, no methodology, no API, stale to 12 July 2026, black market page 404. Not adopted; recorded in docs/10.
- ACM adapter built and run; term premium now feeds the market pricing tile (change +2.0 bp over 63 days at the latest state date).
- BEA key: the owner pasted it into `Macro_Desk/.env` (gitignored, 36 characters, loaded). `desk doctor` reports `bea_api_key_set: true`. BEA fetch now live: real GDP 47 quarters (T10101 line 1, latest 2026Q3 at 4.3 percent SAAR), core PCE 143 months (T20804 line 25, latest 2026-11 index 131.71, 3m annualized 3.71 percent, y/y 3.41 percent). The first attempt used T20805 and returned a dollar level; corrected to T20804 and the bad rows were cleared. With all 19 series present the latest labels moved: Growth and slack Expanding (score +2, 3 of 4 expanding), Inflation Rising (2 hot of 3: core CPI 3.56, core PCE 3.71; breakeven 2.16). No rule, threshold, or version changed.
- DOL weekly claims file (ar539.csv) verified reachable: state-level, not seasonally adjusted, c3 sums to 206,391 initial claims for the week ending 5 December 2026. Primary adapter for the claims level is feasible; the seasonally adjusted national headline is the open piece.
- Evidence tier wording fixed in docs/11: title and abstract screening is a lead, not a foundation; rules rest only on sources read in full.
- Scheduler: `scripts/run_desk.bat` created and run once successfully (all sources, zero errors). ACM prune added (keep newest snapshot only; 16 tests pass). A daily scheduled task runs it at 08:30; the one-line command is in README.
- Git: repo initialised on main with three commits; remote origin https://github.com/Oluwatob1loba/Lapis.git; `.github/workflows/pages.yml` builds site/ and deploys to Pages. `.gitignore` fixed so site/public/data is tracked while /data/ and .env stay out. The owner created the public repository `Oluwatob1loba/Lapis` and the first push succeeded on 23 December 2026 (run 51357402908): checkout, Node 22, `npm ci` and `npm run build` all passed; the `Configure Pages` step failed because Pages is not switched on yet and the workflow token cannot switch it on. The owner must set Settings, Pages, Source to GitHub Actions once; the next push then deploys.
- README rewritten on 23 December 2026 after owner feedback: the front now states what the dashboard is, a table of where each piece stands (US defined and built; China, Nigeria, commodities, assets not started), what the dashboard shows today, and the licence. The round-by-round engineering history moved to the Build log section and docs/07.
- Licence: MIT added (`LICENSE`, Copyright (c) 2026 Oluwatob1loba). The owner wants people to copy the repo and adapt it to their own countries, series and rules, so the earlier no-licence decision was reversed. The README says the licence covers the code and docs, not the data; data stays under each agency's terms and nothing from ICCO is redistributed.
- The owner set Pages Source to GitHub Actions on 23 December 2026. The README and licence commit is pushed to trigger the first deploy.

Follow-ups built on 24 December 2026 (naive benchmarks):
- `desk/benchmarks.py`: for each of the five tile rules, reports label frequencies, the modal label and its share, the persistence share (repeat last month's label) and flip rate, run count, median and longest run, and a hit rate after a label change: did the reference feature the rule reads move in the same direction over the next 3 months (flat counts as a miss; coin flip 50 percent). No threshold or rule changed. `benchmarks.record` writes the report into the `rule_trial` rows (outcome `evaluated`, notes say it is a report, not a pass or fail).
- History start moved from 2022-01-01 to 2010-01-01 in `pipeline.py` and `cli.py`, so the benchmark sample is 2010 to 2026 (about 205 months per rule). State records 300 to 1,022.
- Freeze check hardened: a rule hash change now raises even when the trial row has been evaluated; any change needs a new version and a new trial row (test added).
- BLS requests batched: `fetch_bls_many` sends all BLS series in one POST per 10-year window (3 requests per build instead of 9). BEA fetch retries on non-200 and takes a start year. `adapters.redact` strips the BEA key and any `UserID=` or `api_key=` from stored error strings.
- Site: two benchmark rows under each history strip (repeat last label; always the modal label), a one-line benchmark summary on each tile, and an "Against naive benchmarks" section in the rule panel. Export adds `benchmarks.json`; `site/public/data/benchmarks.json` is generated. `data.js` loads it.
- First report, as of 24 December 2026 (latest-vintage values, not a vintage-first replay):

| Rule | Months | Modal label (share) | Repeat last label | Hit rate after a change (n) |
|---|---|---|---|---|
| Growth and slack | 205 | Expanding 77% | 91% | 26% (19) |
| Inflation | 205 | Easing 47% | 77% | 20% (46) |
| Policy and liquidity | 202 | On hold 76% | 93% | 40% (15) |
| External | 204 | Steady 40% | 61% | 33% (79) |
| Market pricing | 205 | Rising 35% | 53% | 36% (95) |

- Plain reading, recorded as is: the labels are persistent and lagging. Repeat last label is right in 53 to 93 percent of months, so a rule adds information only when it flips. After a flip the reference feature moved the same way 3 months later in 20 to 40 percent of cases, below a coin flip: the flip tends to mark the end of a move, not its start. This is a description of the labels, not a verdict on the rules, and nothing was tuned.
- Tests: 22 pass (6 new in `tests/test_benchmarks.py`). Site rebuilt and checked at 1280 and 420 px: 5 benchmark lines, 5 strips with benchmark rows, rule panel shows the benchmark section, 0 console errors, 0 horizontal overflow.
- `.gitignore`: added `.workbuddy-ai/` (local automation memory created by the scheduler run).

Follow-ups built on 24 December 2026 (claim cards for the twelve US edges):
- `config/graph/edges.yaml`: 12 edges and 18 nodes (13 series or derived series, 5 concepts). Six identity edges E01 to E06 carry the formula in `mechanism`, no trial and no card. Six hypothesis edges E07 to E12 carry sign, lag, mechanism, evidence_refs, claim_ref and trial_id RT-E01 to RT-E06.
- `config/graph/claims/E07.yaml` to `E12.yaml`: rung 0 hypothesis cards. Fields: claim_id, edge_id, version, status (hypothesis), rung (0), trial_id, title, mechanism, prediction (falsifiable, with a size and a horizon), against (what would count against it), test_window with a note on why it starts where it does (E07 2015-01 because EFFR sits at zero before; E10 2022-04 because the TGA extract starts then; E12 notes the window holds one inversion and one recession), confounders (a written list), why_not_causal, source. No estimated coefficients.
- `desk/graph.py`: `load_graph`, `problems`/`validate` (ladder guards), `seed` (writes causal_node and causal_edge, seeds planned edge trials RT-E01 to RT-E06 with the card hash and prediction), `export_graph`. `pipeline.init` calls `graph.seed`; `export` writes `site/public/data/graph.json`; `desk doctor` reports the edge count.
- Guards enforced by `problems`: causal edge without a claim card fails; causal edge with a hypothesis card or missing design fields fails; association edge without a non-planned trial fails; hypothesis edge without a rung 0 card or without a seeded trial fails; identity edge with a card or trial fails; unknown endpoint fails; orphan claim card fails.
- Site: new Edges view (`EdgesPanel.svelte`, nav "Edges"): six hypothesis cards with all fields and glossary-linked text, then the six identity edges with formulas. Glossary gained four terms (claim card, identity edge, hypothesis edge, causal edge), now 43.
- Tests: 33 pass (11 new in `tests/test_graph.py`; export contract now also checks graph.json). Site checked at 1280 and 420 px: 6 cards, 6 identity rows, 51 glossary links in cards, 0 console errors, 0 overflow.

## Problem definition v1.0 (24 December 2026)

- Owner feedback on 24 December 2026: "a few defined states" risks doing more damage than good; a few must be earned, not forced. The final output is a dashboard for credible, traceable, unbiased state awareness of whatever is in focus (an economy, a yield, inflation, a currency), at every level, not a snapshot and not signals. Public, forkable, adaptable. Free data only. The definition must cover the whole desk, not only the US.
- `docs/00_problem_definition_v1.md` written: the one job; state awareness defined; the seven questions (identity, position, direction, composition, drivers, uncertainty, priced in); state is a vector not a label; objects, domains and levels; the horizon; a worked example on the US 10-year yield (5.03%, 98.8th percentile, real 2.86 + breakeven 2.17, term premium 0.66, 2s10s +17 bp); unbiased rules U1 to U10; the data and claim chains; credible arrival; the causal ladder and balance-sheet identities; scope by role; per-piece definitions for the US, China, Nigeria, oil, cocoa, US and NGX equities, crypto; data rules; done-tests; how others adapt it; what changes in the current build.
- Decisions D42 to D48 recorded in docs/01: v1.0 as front door; state is a vector not a label; top five retired in favour of user pins; scope by role; asset boundary; object pages are the product; staleness per series.
- Research used: the owner's books (Naughton, Pettis, Obstfeld-Rogoff, Eichengreen, Reinhart-Rogoff, Ilmanen, Damodaran, Geman, Kilian, Hamilton, Kim-Nelson, Hyndman, Hernan-Robins, Lopez de Prado, Burniske, Princeton bitcoin, BIS stablecoin papers, Giannone nowcasting, Croushore-Stark, Global Money Notes 1-31, BIS Annual Economic Report June 2026, Biggs-Mayer-Pick, WTO oil volatility); NBS GDP rebasing document (base 2019, N205.09tn in 2019, N372.82tn in 2024, 41.7% above old 2019, services 53.09%, agriculture 25.83%, industry 21.08%, informal 42.5%); NBS CPI rebasing (base 2024 = 100, weights 2023, 934 items, 13 divisions); site reachability checks for NBS, CBN, FMDQ, NGX, NBS China, PBoC, SAFE (reachable), DMO (no response), China Customs (412); DBnomics search probe.
- Consequence for the next build: object pages are the product. The 10-year yield page is first, built from the worked example. The five domain tiles stay as navigation; their labels are headlines, not the state. The desk-chosen top five is retired. Staleness is set from each series' observed lag.
- The China build needs no further definition round: objects, sources, caveats and done-test are in docs/00 section 7.2.
- Owner correction, 24 December 2026: the US rate complex is broader than the 10-year yield, and the same holds for every other country and every element of the desk. The 10Y is a start, not a solid understanding of what US rates are saying, still less how that reaches markets and the system. Decision D49 recorded: an object is a complex, not a single series. `docs/00` amended in four places: section 2.3 gains rule 5 (objects are complexes, with the rate-complex legs spelled out and the same rule applied to growth, inflation, external and the balance sheet); section 2.5 is retitled so the 10Y is one leg of the rates complex; section 7.1 lists the rate complex legs and the same breadth for each US object; section 12 item 1 names the rate complex as the first page, with the 10Y as its anchor view. README updated to match.

## Object page 1: US rate complex (24 December 2026)

- `docs/13_us_rate_complex.md` written first, before any scoring: the object definition (seven parts, every leg), sources and status of each leg, derived formulas, rule `US.R1.RATES` version 1.0 with thresholds, read-change flags F1 to F6, trial RT-US-007, benchmark plan, and what the page shows.
- Series registry grew from 22 to 46: 13 fetched legs (nominal 6m, 1y, 3y, 7y, 20y; real 5y, 20y, 30y; ACM term premia 2y and 5y; ACM risk-neutral yields 2y, 5y, 10y) and 11 derived legs (breakevens 5y, 20y, 30y; 5y5y forward breakeven; forwards 1y1y, 2y1y, 5y5y; spreads 2s10s, 3m10y, 5s30s; curvature 2s5s10s). The 19 core series are unchanged; new roles are leg and feature.
- Adapters: `fetch_acm_many` (one xls download feeds every ACM column; the registry's old `ACM10` label was corrected to `ACMTP10`), `fetch_auctions` (Treasury FiscalData `auctions_query` for 2y, 10y, 30y; 291 auctions since 2016 stored in the new `auction` table). TIC foreign holdings and Fed H.4.1 are not wired: the MFH files served on 24 December 2026 are stale (mfh.txt January 2023, mfhhis01.txt December 2025). Credit spreads are licensed and not stored. All three are shown on the page as missing with the reason.
- Rule `US.R1.RATES` v1.0: headline earned from the 10y percentile (High at or above 80, Low at or below 20, else Mid); vector always present: level, real stance, inflation compensation, term premium, curve (Inverted / Flat / Steep), priced path (Cuts / On hold / Hikes), momentum (Rising / Range-bound / Falling with real-led or breakeven-led driver), curve momentum; six read-change flags; identity residuals recorded.
- Read on 23 December 2026: High; real 2.86% (99.1st), breakeven 2.17% (45th), term premium 0.66% (90.7th); curve Flat, 2s10s +17 bp, 3m10y +57 bp, 5s30s +55 bp, curvature -15 bp; priced path Hikes, 2y minus EFFR +72 bp, 1y1y 4.97%, 2y1y 4.86%, 5y5y 5.19%; momentum Range-bound, 10y +7 bp over 63 days, real +23 bp, breakeven -16 bp, term premium +8.5 bp; risk-neutral 10y 4.39%; identity residual nominal minus risk-neutral minus term premium -0.02 pp (ACM rounding). Active flag: F5 (5y5y forward breakeven -18 bp over 63 days).
- Benchmark (RT-US-007, 204 months): persistence 87.7%, modal label Low 39.2%, hit rate after a label change 52% (n = 25, coin flip 50%). Reported as they are; no threshold tuned.
- Site: `RatesComplex.svelte` replaces the old rates view as the "US rate complex" route: eight stat cards, the seven questions plus what would change the read, direction by horizon, full curve now / 3m / 12m, 2s10s history, 10y real and breakeven, nominal vs risk-neutral, term premium, benchmark line, the full leg table (36 legs plus 3 missing rows), auction table, frozen rule text. Board heading changed from "Top five now" to "US board" to match D44. Glossary grew from 43 to 50 terms.
- Tests: 38 pass (5 new in `tests/test_rate_complex.py`: forward formula, breakeven and spreads on an in-memory store, the rule vector and flags, insufficient handling, rates.json export contract). Browser check in Chrome at 1280 and 420 px: zero console errors on board, rates, edges, glossary and inflation routes; 39 leg rows; 3 missing chips; 6 flags with 1 active; 12 auction rows; no horizontal overflow.
- Still open after this page: staleness per series (D48) is not implemented, so the fixed lag rule still applies; the External tile evidence ids still point at the base dollar series instead of the derived features; foreign holdings, Fed holdings and credit spreads remain missing legs; RTDSM backfill, revision sensitivity, golden values and a formal Playwright suite are unchanged.

## US completion step 1 (27 December 2026)

- Evidence ids, per-series staleness (D-048) and net liquidity window: `desk/rules.py` now writes `US.S5.DOLLAR_BROAD_CHG3M` and `US.S5.DOLLAR_BROAD_PCT` once each in External evidence (all six frozen rule hashes unchanged; `desk/benchmarks.py` and `site/src/lib/format.js` accept old and new ids), replaces the fixed `LAGS` with `age = as_of - period_end(last observation)` against `lag_days + release_interval_days + grace_days` from new registry fields in `config/series/US.toml` (90th-percentile observed-lag path built and fixture-tested, documented lags used in step 1, derived series stale when any parent is stale), and prints `window: 4.7 years` beside the Ample sub-label; on 24 December data External reads Strengthening / High at age 6 days (stale after 12) instead of stale; 42 tests pass (38 existing plus TEST-EVID-ID, TEST-STALE-PER-SERIES, TEST-US-STALE-BASIS, TEST-US-WINDOW-SHOWN), full `desk build` and `npm run build` green.

## US completion step 2 (27 December 2026)

- Publication dates (P-1) and calendar lookup: `desk/schema.sql` and `desk/migrate.py` add `published_basis` and `period_end` to `observation`, `trial_id` to the `state_record` primary key (append-only, with `v_state_current`), and `release_calendar` seeded from `config/release_calendar.json` (538 agency dates from the Philadelphia Fed BLS Employment Situation release-date file 1966 to 2010 plus BEA's 23 December 2026 PCE release); after a database backup, all 261,146 formula-dated rows were migrated in one transaction to calendar (143), observed (143,409) or safe assumed (117,594) dates, and adapters no longer invent publication dates on new fetches (calendar date when known, first-seen date otherwise); November 2026 core PCE now reads 2026-12-23 calendar, so `US.T2.INFLATION` omits it at 15 December and includes it at 23 December; inflation features use calendar-month lookup with the written reason `base month not published (lapse in appropriations)` and no interpolation; 0 of 203 month-end inflation labels move from the publication-date migration (HY4: 0 of 198 at a 58-day lag), while the October 2025 gap repair moves 1 month-end label (2026-02-28 Rising to Sticky), recorded under new `RT-US-00x-P1-*` trial rows with `vintage_policy` stated and no old state record edited; 45 tests pass (42 existing plus TEST-US-PUBDATE, TEST-US-GAP-MONTH, TEST-ST-MIGRATION), full `desk build` and `npm run build` green.

## US completion step 3 (27 December 2026)

- Rate page ship gate and chance rate (P-10): the rate complex page now shows the answers to all seven questions plus "what would change this read" as eight always-visible headings with the drawer removed, per-vector "as of" dates, stale badges with reasons and provisional badges, "36 of 39 legs present", four equal-size 1, 3, 6 and 12 month changes on every vector item, sentence flags with codes as small suffixes, "th percentile, 10-year window" wording, the named headline "10-year yield: High against the last 10 years", "market pricing, not a forecast" beside Hikes, and no global horizon buttons on this page; `desk/export.py` resolves parent chains for all 14 derived legs so each leg and parent carries a source URL (zero null URLs); `desk/benchmarks.py` adds `chance_rate, chance_p05, chance_p95, n_flips, n_flat, vintage_policy` per rule from 1,000 shuffles of the feature's own monthly changes with a fixed seed (External 34.1% against 33.8% desk, Market pricing 34.1% against 35.8% desk, rates 51.2% against 52.0% desk), and the "coin flip 50%" line is gone from the page and the rule panel; 47 tests pass (45 existing plus TEST-RP-SHIP, TEST-ST-CHANCERATE), full `desk build` and `npm run build` green, manual smoke at 1280 and 420 px with zero console errors and no horizontal scroll, all six frozen hashes unchanged.

## US completion step 4 (27 December 2026)

- TIC and H.4.1 legs, primary routes, net liquidity backfill: `desk/adapters.py` gains description-resolved, text-asserting parsers for Fed H.4.1 XML zip (table 5 Wednesday levels only), Fed H.10 XML zip (daily), DOL claims PDF (54 SA weekly rows, thousands) and Treasury TIC `slt_table5`, `slt_table3` and `mfhhis01`, with recorded fixtures for all sources and resolved codes written to `source_code_log` at first fetch (OPEN-R03); primary routes run in parallel with FRED (240 overlapping Wednesdays agree within 0.05 USD bn), FRED stays `system_of_record` and `redistributable = false` until one clean week of agreement (Q6 default deny); the rate page closes the foreign holdings and Fed holdings gaps with the TIC October 2026 leg (USD 9,326.013bn, cross-checked against slt_table5 9,326.0bn), the older pre-2020 MFH basis as a separate leg with a break marker at 2020-01, and Fed holdings of Treasuries outright (USD 4,606,635 million at 16 December 2026), leaving only credit spreads as a missing leg; `US.S4.NET_LIQ` history extends from 4.7 to 10.2 years (start 2016-09-28) using H.4.1 total assets minus reverse repo: others minus TGA before 2022-04-20 under append-only trial `RT-US-003-P4-1` with no rule change; 50 tests pass (47 existing plus TEST-ADAPTER-PRIMARY, TEST-US-TIC, TEST-GOLDEN first part), full `desk build` and `npm run build` green, manual smoke at 1280 and 420 px with zero console errors and no horizontal scroll, all six frozen hashes unchanged.

## US completion step 5 (27 December 2026)

- Repairs from the whole-product return: `input_fingerprint` and `canonical_trial` in `desk/pipeline.py` and `desk/schema.sql` give one trial per rule version and data policy (28 legacy copies marked `duplicate of`; two builds in a row add no trial row); backup retention in `desk/store.py` and `desk/migrate.py` keeps 3 latest, 7 daily and 1 per migration after two restore tests passed, freeing 1.42 GB; `is_inflation_protected`, `is_floating` and `auction_group` in `desk/adapters.py` and three auction groups (Nominal 89, Inflation-protected 13, Floating 18) on the rate page stop mixed averages; `US.S6.TIC_OLD_BASIS` gets a closed-series state, never "late"; `config/holidays.toml` and `expected_release()` in `desk/export.py` move expected dates past weekends and holidays with "Expected 24 December. Not seen yet." text; board copy and global horizon buttons cleaned; `STATE.md`, `BUILD_HANDOFF.md` and `README.md` brought to the true state; 55 tests pass (50 existing plus TEST-RULE-LEDGER, TEST-BACKUP, TEST-US-AUCTION-TYPE, TEST-CALENDAR, TEST-BANNED-WORDS), full `desk build` and `npm run build` green, zero console errors and no horizontal scroll at 1280 and 420 px, six frozen hashes unchanged.

## Route test from the laptop (step 6, 27 December 2026)

- Opened 70 addresses once from the laptop and saved 62 bodies in `research/samples/`, with status, content type, size, date, terms sentences and U-to-R resolutions in `research/route_test_v1.md`: 51 works (HTTP 200), 19 blocked, 0 changed. China official pages (NBS SDDS history and summary, PBoC index and flow tables, SAFE index, BIS CSV zip, SF Fed China CAT CSV/XLSX, CFETS), CFTC COT, World Bank Pink Sheet XLSX/PDF, JODI, DefiLlama host, Fed G.17 XML zip and Census US imports from China all opened; NBS Nigeria home, CBN statistics database and DMO files timed out or hit proxy 502, and EIA, NOAA, Baker Hughes, StoneX, SEC EDGAR and IMF Nigeria summary returned 403. Every U becomes R or a gap reason; OPEN-R06, R08, R10, W01 to W03 and W05 to W10 answered or left at their defaults, with OPEN-W06 (Census seventh pair) and OPEN-R02 (RTDSM vintage date) answered. Exact terms sentences recorded for BIS, World Bank, Coin Metrics, CoinGecko, DefiLlama, French data library, Philadelphia Fed and NGX; NBS China, PBoC, NBS Nigeria, CBN, DMO and CFETS terms remain unread so default deny holds. 55 tests still pass.

## Object template from config (step 7, 27 December 2026)

- `config/objects/US.OBJ.RATES.toml` and `desk/objects.py` write `site/public/data/objects/US.OBJ.RATES.json` (253,022 bytes) from `desk/export.py`: eight templated lines from store values with missing forms (max 25 words), 8 dimensions, 10-year main chart with 20th and 80th percentile lines (1.67 and 4.27), curve cross section, 2 composition blocks, 5 links, 5 certainty lines, priced in, 6 change conditions, 40 legs, 1 named gap, 3 auction groups. Shared blocks in `site/src/components/object/` plus `CollapsibleBlock.svelte` and one `ObjectPage.svelte` in spec order; `RatesComplex.svelte` removed. Rate page renders from config with 588 visible words at 1280 by 800 (700 budget), 8 of 8 lines above the fold at 1280 and 6 of 8 at 420 by 900, zero console errors, no horizontal scroll. Secondary evidence blocks are closed by default with one-line summaries and open on click or from the eight lines; charts carry a 10-year window, percentile lines, keyboard navigation, text readout and table view. Six font sizes (12, 13, 15, 17, 22, 30) and neutral state words in `site/src/app.css`; `@playwright/test` and `site/tests/object.spec.js` added. 63 Python tests plus 4 Playwright tests pass, full `desk build` and `npm run build` green, six frozen hashes unchanged, and every observed value, as-of date, status and benchmark in `rates.json` is unchanged from before step 7.

## Desk shell, all 40 routes (step 8, 27 December 2026)

- `config/objects/` holds 27 object configs: `US.OBJ.RATES` is live; the other 26 are stubs with id, route, place, title, definition, the question 1 copy, planned legs and build step (US 9 or 10, China 16, Nigeria 18, oil 19, cocoa 20, BTC and ETH 21). `desk/objects.py` writes `objects/index.json` (17,700 bytes, 27 entries) and `objects/live.json`, and moves compare tabs and auction rows into `objects/US.OBJ.RATES.detail.json` (141,351 bytes) so the object page first screen is 140 KB and the full load with detail is 284 KB, under the 300 KB first-load limit.
- `desk/export.py` writes `board.json` in the new shape (60,995 bytes): three places by five columns, status counts (27 objects, 1 live, 26 not built, 0 inputs late), the note line "The words come from a separate rule for each place. Open a cell to see its scale.", strip (Oil, Cocoa, BTC, ETH, all Not built), eight other objects with no tile, came out in the last seven days and due in the next seven days; `rules.json` carries six rules with `kind` (five tile rules and `US.R1.RATES`); `sources.json` has 18 source groups and 28 named gaps; `manifest.json` lists 14 files. `desk/ledger.py` adds `series_title` to release rows and `desk/pipeline.py` writes the ledger before export so the board reads fresh releases.
- Site: `site/src/lib/routes.js` holds 40 routes and five redirects; `site/src/lib/data.js` loads per route; `site/src/App.svelte` provides the header (five places and Reference menu), path line, help strip, search, footer and device pins; `site/src/components/Board.svelte` renders the state table and second screen; `PlaceHome.svelte` serves all four homes with the links drawing and the same links as text; `NotBuilt.svelte` shows the eight questions, question 1 copy, planned legs and build step; short first versions of `MethodPage`, `RulesPage`, `SourcesPage`, `ExportPage`, `ForkPage`, plus `EdgesPanel`, `ReleaseLedger`, `GlossaryPage` and `SeriesPanel` for `#/series/<id>`. Unknown addresses show "No page here" and the menu. `site/src/app.css` keeps six type sizes and neutral state words.
- `tests/test_step8.py` adds TEST-PAGE-COUNT, TEST-BOARD-MATRIX, TEST-STATES, TEST-PLAYWRIGHT on all 40 routes and five redirects, and the first-load check under 300 KB. 71 Python tests pass (63 existing plus 8), full `desk build` and `npm run build` green, zero console errors and no horizontal scroll at 1280 and 420 px. Visible words: board 250 (350 budget), homes 283, 197, 242 and 120 (400 budget), method 557 (900 budget). Six frozen hashes unchanged. Step 8 is marked ship; pushed fast-forward with steps 6 and 7.

## Stage 2: China module

- Defined in docs/00 section 7.2. NBS, PBoC, SAFE series; object pages; cross-check proxies; credibility notes.
- Credit impulse definition; total social financing composition; saving minus investment balance; augmented deficit.
- Same done-test as in docs/00 section 9, plus the China cross-checks in section 7.2.

## Stage 3: Nigeria module

- CBN, NBS, DMO, NGX, FMDQ; official, parallel, and spread FX; non-oil GDP emphasis; fiscal channel.
- Structural break register active: June 2023 FX unification, May 2023 fuel subsidy removal, 2025 GDP and CPI rebasing. Post-break scoring; provisional labels below 24 monthly observations; default-history prior; stablecoin leakage context series; NDU and MPC calendar.
- Same usable gate plus parallel FX method documented.

## Stage 4: Commodities

- Oil and cocoa as separate modules. World Bank Pink Sheet first; EIA and ICCO/ICE as access allows.
- Oil shock mix reading; curve and inventory mechanics; cocoa storage logic; ICCO quarterly source.
- Typed links into Nigeria; cocoa weight caution visible.

## Stage 5: Assets

- US and NGX equities; crypto registry and fundamental layer; Asset Lens fields.
- Currency-consistent valuation; double-counting check; normalised earnings; peer-group multiples.
- Crypto three questions per token; float and unlocks next to market cap; NVT as context; stablecoin class; valuation as scenario.
- Named tail scenarios: dollar crash, digital dollarisation.

## Stage 6: Theses and models

- Thesis card, path-dependent scenarios, backtests. Not now.
- At this stage only: purged walk-forward and combinatorial purged cross-validation, deflated metrics, probability of backtest overfitting, scenario simulation (docs/09 section 5).
- Optional: one dynamic factor nowcast pilot under the same gate as the latent regime pilot; break-date scans for contested dates; oil shock decomposition estimates.

## Deferred method work

- Latent growth regime pilot (two-state Markov switching, research view). Proposal: Stage 1 research if time allows, otherwise Stage 2.
- Benchmark comparison for all forecastable series and surprise in the changelog: Stage 2.
- Dynamic factor nowcast pilot: Stage 2 at the earliest, and only if wanted.
- Causal effect estimation: not in v0. Claim cards record designs; no g-methods engine.

---

## Open questions

1. Stop rule: deferred by the owner; open it later.
2. Repo name and public GitHub URL. Owner leaning to the name Lapis (23 December 2026); URL not set yet.
3. Code licence and docs licence for public release.
4. Crypto registry: which coins after BTC and ETH, and what evidence makes a coin "legit".
5. Cocoa source for Nigeria stage: World Bank Pink Sheet first; ICCO/ICE terms to verify.
6. Whether the owner wants the top-five layer written by the desk (suggested) or by hand each week.
7. Whether Round 4 rules should be pure percentile rules, threshold rules, or both.
8. RTDSM terms of use, download format, and exact series definitions (payrolls in particular).
9. Whether the latent growth regime pilot runs in Stage 1 research or waits for Stage 2.
10. Domain sources: verify the NBS GDP rebasing details against the NBS release; ICCO terms of use and subscription status; how far back the CBN MPC archive goes; a data source for the peer-to-peer naira stablecoin premium.
11. Whether to add carry or earnings-yield reads to the US Market pricing tile in Stage 1. Closed: no (D38). D41 added the four curve series: 19 series.
12. Kilian and Hamilton joint oil paper not supplied. Three Kilian papers are used; nothing depends on the missing paper.

## US inflation page (step 9, first page, 27 December 2026)

- `config/objects/US.OBJ.INFLATION.toml`, frozen rule `US.V2.INFLATION` (`84aafb35f3b4361ee61a3b8fae50804228325adcbed3949784adfe6655085aaf`) and trial `RT-US-009` are live. The page renders from config with 8 lines, 8 dimensions, 13 of 16 legs present, 3 named gaps (October 2025 never published, so the 12-month rate for October 2026 is blank), composition as a note ("Contributions not shown"), 4 links (1 identity, 2 hypotheses, 1 association). `InflationCockpit.svelte` removed; shared blocks take row_head, svg-off cross section, association links and note-only composition. `tests/test_step9.py` adds TEST-US-VECTOR-FREEZE, TEST-US-IDENTITIES, TEST-US-GAP-MONTH, page suite, neutral colour and first load under 300 KB. Commit `38ed621`.

## Steps 9 and 10 data and rules (27 December 2026)

- Data and rules for steps 9 and 10 built; page layouts for policy, growth, balance sheet, external and equity backdrop held until the new UI/UX spec arrives. `US.V3.POLICY` dropped as written: RT-US-010 is not registered and no rule is written; policy data (EFFR target range low and high from the same NY Fed answer, SOFR) is fetched and stored for later use.
- 21 series added to `config/series/US.toml` (93 in the export): policy target range and SOFR; GDP contributions (BEA T10102), real GDI (T11701), real income less transfers (T20600), real consumption (T20803), weekly hours (CES0500000002), JOLTS openings rate (JTS000000000000000JOR), productivity (PRS85006091); trade exports and imports, current account, receipts and payments (T40100), nominal GDP (T10105), corporate profits (T11200); H.4.1 total liabilities and capital (RESPPL_N.WW, 1,253 weeks, equals total assets to the dollar).
- `desk/adapters.py`: `fetch_effr_many` (one answer feeds EFFR and the target range), `fetch_sofr`, BLS flat files now read quarterly periods as well as monthly, H.4.1 spec for total liabilities and capital (fixtures refreshed). `desk/migrate.py`: publication dates for weekly and monthly series now follow documented lag days where no calendar rule applies (H.4.1 +1 day, H.10 +3, TIC +45, DOL +5, all assumed), so primary-route history is visible at past as-of dates; new assumed sets `BLS_15TH_2M` and `QUARTER_END_2M`.
- Rules frozen: `US.V1.GROWTH` (`252f3df963d29ab8f9ed6c37377551203b670a7fbbdf75f8fabf27c00276211d`, 14 inputs, trial RT-US-008), `US.V4.EXTERNAL` (`4832e6ce96652a366e8dce12f6e6af25e6f6c7dc6b17ec5847b34e7a20f487d4`, 10 inputs, RT-US-011), `US.V5.BALANCE_SHEET` (`e01eda0adbb01ef34d855bb8fc2badbd759f1daa7eff012120ebfeb664e35d41`, 10 inputs, RT-US-012). Six earlier hashes and `US.V2.INFLATION` unchanged.
- Records from 2010 to 24 December 2026 in `v_state_current`: Growth High (GDP 4.3%, 80th, 40 quarters; payrolls 47k, 12th, Low; unemployment 4.0%, Mid; claims lowest in 10 years, Low; contributions sum 4.25 against GDP 4.3, residual 0.05), Balance sheet Mid (total assets USD 6,749.7bn; assets minus liabilities and capital 0.0; net liquidity residual -0.009bn; overnight reverse repo 9.9bn, flag F3 active), External High (broad dollar 125.88, 94.8th; 3-month change +5.47%; current account residual -1.0 USD m). Benchmarks recorded on each trial: V1 hit 24.2% on 33 changes, chance 33.6%; V4 hit 50.0% on 16, chance 54.0%; V5 hit 85.7% on 7, chance not computed.
- `tests/test_step10.py` adds TEST-US-VECTOR-FREEZE, TEST-US-IDENTITIES (GDP contributions, assets = liabilities + capital, net liquidity, current account; synthetic breaks flagged), rule records and pages-held checks. 87 Python tests pass; full `desk build` and `npm run build` green; live objects stay 2 of 27.

## Step 8b and step 12 (28 December 2026)

- Step 8b: shared box and link library (`config/library/nodes.toml` 123 boxes, `links.toml` 186 links, `pairs_breaks.toml` 7 China pairs and 6 Nigeria breaks) and `site/public/data/library.json`. All 27 maps render before China and Nigeria data; tile lights, side card, push mechanics (arrows only, no numbers) and phone layout built in `MapSection.svelte`, `CausalMap.svelte`, `SideCard.svelte`, `map_logic.js`. L4 sign repaired to minus with the 2017 Federal Reserve note. Non-arithmetic links stay theory.
- Step 12: Philadelphia Fed RTDSM change-only rows (`origin='rtdsm'`, 5,564 rows: GDP 2,276, payrolls 1,895, unemployment 359, core CPI 1,034) with `license='local_only'` in `config/series/US.toml`. `desk/rules.py` gains `Book(vintage=True)`, `replay_as_of` and `revision_summary`; past labels use vintage rows only (no look-ahead from latest-vintage raw rows), the live read stays latest-vintage. `desk/migrate.py` preserves RTDSM vintage dates. Question 6 on US inflation says "First and latest differ." and its certainty block carries the counts; `revisions.json` exports labels, flags and counts (550 revised observations across 4 of 4 series) with `vintage_values_exported: false`. Core PCE remains "mixed: PCE latest".
- `tests/golden/us_2026-12.json` holds all 12 golden values from `04_US.md` section 9; all match stored data. Current account basis note: stored BEA NIPA T40100 line 33 is USD million SAAR (-1,448,201 in Q3 2026), release quotes the unannualised quarterly flow (-361.4 USD bn); SAAR / 4 agrees within 1.0 USD bn. No value was altered to match.
- OPEN-R01: DOL national seasonally adjusted initial claims history (1967 to 2026, 3,126 weekly rows) fetched from the official query form and stored under `origin='dol_history'` without overwriting the PDF rows or FRED convenience read.
- `tests/test_step12.py` adds TEST-RTDSM-ASOF, TEST-REVISION-SENS, TEST-GOLDEN and TEST-ADAPTER-PRIMARY (RTDSM part) plus TEST-CLAIMS-HISTORY. 105 Python tests pass; full `desk build` green; all ten frozen hashes unchanged. Fed primary routes stay in parallel (2 of 7 clean days, since 27 December) and `redistributable` stays false.

## Steps 8c and 8d: engines and restyle (29 December 2026)

- Step 8c: `desk/engines.py` exports `site/public/data/engines/rates.json` (573 weekly dates from 2016-01-08 to 2026-12-24, `as_of` taken from `rates.json`, 10 tenors and 7 parts with gaps kept as gaps). `Engines.svelte` adds the tab frame on every live object page, with the chosen tab in the address (`?tab=slug`), 6/3/2 columns, arrow keys and lazy figure load. Shared Rules, Links and Data engines; What-if lab, Curve through ten years and Split on the rates page; Time and revisions on inflation. Rules sliders take their start values from stored features, never from theory links.
- Step 8d: palette, type and phone rules from the UI/UX spec on the board, homes, links page and reference pages. Archivo bundled in `site/src/assets/fonts/` with the OFL licence beside it, 13 px floor, navy header, ice help strip. Board cells fill the side card with the page's anchor box on hover or focus. The four homes use the map component: one box per object page in the place plus the outside boxes that feed it (US 1, China 3, Nigeria 3, commodities and crypto 4), with the table below. `#/links` is the whole-desk map (27 pages, 83 cross-page links in 68 lines) above the Links engine with all 186 links and the claim cards where one exists. `docs/ADD_A_PAGE.md` added. `index.html` title and favicon on the palette.
- Tests: `tests/test_step8c.py` (13 tests) and `tests/test_step8d.py` (8 tests). 126 tests pass; `npm run build` clean; zero console errors on all routes at 1280 and 420 px; first load under 300 KB on every page type; all ten frozen hashes unchanged.
- Docs: README, STATE.md and BUILD_HANDOFF.md rewritten to match the current state and to drop local paths and internal working references.
