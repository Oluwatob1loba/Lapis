# Macro Desk

A local-first macro research desk. Stage 0 problem definition is complete for the United States module. The stack is chosen. The method layer, the domain layer, and the rates layer are absorbed. Round 4 (US state rules and thresholds) is signed off in docs/12 (23 December 2026). Stage 1 (US skeleton) is built and the usable gate is met locally (23 December 2026).

## Status

**STAGE 1 US SKELETON BUILT. USABLE GATE MET LOCALLY. CHINA AND NIGERIA NOT READY.**

Round 3 is complete: stack blueprint, adversarial review resolutions, verified source access. Round 3.5 added the method layer: six method sources turned into build rules in docs/09. Round 3.6 added the domain layer: nineteen domain sources and three official URLs turned into reading rules in docs/10, including an explicit promotion test for edges, a Nigeria structural break register, a release ledger, and stablecoins as a Nigeria FX channel. Round 3.7 (23 December 2026) indexed every shared source in research/corpus_index.md and the Global Flows link list in research/globalflows_links.md, settled the tooltip stack (D39), closed the carry-read question (D38), deferred image-only sources until OCR, and set defaults for the open data items (D40). Round 3.8 (23 December 2026) read the two PDFs in full (NBS GDP rebasing, now verified and absorbed in docs/10; Giannone, Reichlin and Small nowcasting paper, notes in docs/10 section 8.1), opened every link in the Global Flows list (339 of 394 identified; 14 read in full; 134 captured; 191 resolved to title and abstract through OpenAlex; 55 unread), adopted the rates layer in docs/11 (four blocks, ten curve pairs, four curve regimes, the risk curve, the basis), added six rates rules, added tooltip explanations through a shared glossary (docs/03 section 4.2, config/glossary.yaml), and proposed D41 (full curve set on the US Market pricing tile). The owner's proceed on 23 December 2026 confirmed D39, D40, and D41 (US series 15 to 19). Round 4 (docs/12, visual summary 05_round4_state_rules.html) drafts the five US state rules with inputs, features, windows, thresholds, label maps, and plain-English rule text; the curve classifier; the five method items (state kind per tile, revision class and vintage source per series, freeze list, first claim cards, benchmark set and evaluation window); the three domain items (edge rungs and promotion test, release ledger format, scenario register); and the rates items. The owner signed off Round 4 on 23 December 2026. Stage 1 builds the US module next. China and Nigeria are **NOT READY** until the US gate passes.

Stage 1 (23 December 2026) built the US skeleton: the SQLite system of record with bitemporal observations and content-addressed raw snapshots; 19 core series, all 19 present (real GDP and core PCE load through the BEA key in the local `.env`); derived breakeven, net liquidity, claims percentile and broad dollar features; the five state rules and the curve classifier frozen at version 1.0 with six planned trial rows (RT-US-001 to RT-US-006); the release ledger with benchmark surprise; the exported JSON; and the site with the five-tile board, the top-five block, the inflation cockpit, the rates and curve view, the release ledger, the glossary page, the rule panel and the tooltip layer. The 10y ACM term premium is live (NY Fed xls, sheet ACM Daily, column ACMTP10). Gate check: every tile renders from real data with provenance; every label opens its rule and inputs; missing inputs show on the tile and in the rule panel; the stale state is implemented and unit-tested; a rule change without a trial row raises an error. Still open in Stage 1: claim cards for the US edges, RTDSM vintage backfill, revision-sensitivity comparison of labels, naive benchmark bands, primary adapters for claims, Fed assets and the broad dollar (so those raw levels can be stored from the primary agency), a formal Playwright suite, and the GitHub Pages deploy (workflow ready, first push pending).

## Folder map

- `00_problem_definition.html` - Stage 0 brief v0.5. Visual, self-contained.
- `01_stack_blueprint.html` - Round 3 visual blueprint: stack, data flow, provenance, US slice, stages.
- `02_method_layer.html` - Method layer visual summary: seven changes, edge evidence ladder, state kinds, vintage replay, trial log.
- `03_domain_sources.html` - Domain layer visual summary: nine changes, promotion test, China credit flow, Nigeria break timeline, oil shocks, stablecoins.
- `04_rates_and_explanations.html` - Round 3.8 visual summary: four rates blocks, four curve regimes, the risk curve, the basis, and a tooltip with its explanation lines.
- `05_round4_state_rules.html` - Round 4 visual summary: the five US tile rules, thresholds, the curve classifier, the 12 edges, the checklist, and the scenario register.
- `docs/01_scope_and_decisions.md` - scope, sequence, decisions D1 to D41, open items.
- `docs/02_state_variable_framework.md` - state variables for US, China, Nigeria, crypto, commodities.
- `docs/03_visualization_and_provenance.md` - statistical visual language and provenance rules.
- `docs/04_graph_engineering_notes.md` - graph engineering undercurrent.
- `docs/05_books_foundations.md` - notes from the three foundation books, the six method sources, and the domain sources.
- `docs/06_adversarial_review.md` - red-team findings and their resolutions.
- `docs/07_r_and_d_backlog.md` - R&D rounds and open questions.
- `docs/08_stack_and_build_plan.md` - Round 3 stack, schema, sources, build stages.
- `docs/09_method_foundations.md` - what the six method sources change in the build.
- `docs/10_domain_sources.md` - what the second batch of domain sources changes in the build.
- `docs/11_globalflows_adopted.md` - what was read in the Global Flows link list and what the desk adopts: rates layer, curve regimes, risk curve, basis, six rates rules.
- `docs/12_round4_us_state_rules.md` - Round 4: five US state rules with thresholds and label maps, curve classifier, method items, domain items, scenario register.
- `config/glossary.yaml` - one entry per technical term (39 terms): plain line, how-to-read line, technical line. Every tooltip reads from it.
- `config/series/US.toml` - US series registry: 19 core series plus 3 derived feature series, each with source, adapter, store policy, revision class and vintage source.
- `desk/` - Python package: schema, config, snapshot store, source adapters, derived series, state rules, release ledger, export, CLI.
- `tests/` - pytest suite for the rules, curve classifier, store, freeze check and glossary.
- `data/` - local system of record: `desk.sqlite` and content-addressed raw snapshots in `data/raw/` (not for public release).
- `site/` - Vite + Svelte 5 + Observable Plot front end. `site/public/data/` holds the exported JSON the site reads; `site/dist/` is the built site.
- `research/sources.md` - candidate sources.
- `research/source_access_verified.md` - verified access facts as of 22 and 23 December 2026.
- `research/corpus_index.md` - every source the owner has shared, with status (absorbed, indexed, deferred, pending) and where it lands.
- `research/globalflows_links.md` and `.csv` - the Global Flows link list, 394 unique links by section, with a priority shortlist and reading status.
- `research/globalflows_resolved.csv` - per-link outcome: HTTP status, read level, resolved title, year, venue, citations, abstract flag.

## Scope (confirmed with corrections)

- Macro: United States, China, Nigeria, as three separate country models, in that fixed order. US first.
- Equities: US listed and NGX.
- Crypto: portable fundamental layer, starting BTC and ETH, open to more coins through a registry. No meme coins.
- FX: NGN only, inside the Nigeria model.
- Commodities: oil and cocoa, both required, separate workstreams.
- Horizon: 3, 6, 12 months. Weekly macro refresh, daily market prices.

## Non-negotiable rules

- No signals, no forecasts presented as facts, no charting platform, no execution.
- Visual means statistical: distributions, contributions, histograms, bands, scatter, heatmaps, small multiples. Not label pills.
- Provenance on everything: source, series ID, as-of, vintage, transform, status.
- Primary agencies are the system of record. FRED and ALFRED are ephemeral research tools, never stored. No FRED levels in the public repo.
- Neutral state labels. No buy or sell colours.
- Do not overweight oil in Nigeria. Cocoa is required but is not a primary Nigeria macro driver.
- Missing data is shown as missing. No silent interpolation.
- Local only, free public sources, no paid feeds in v0. Free API keys only, kept in a local `.env`.
- Board capped at five tiles. Top-five "what matters now" layer with written reasons and expiry.
- Every variable carries a channel tag: earnings, discount_rate, risk_appetite, or context.
- Stop rule deferred by the owner. Stage gates pause progress, they do not kill the project.

## Method rules (docs/09)

- Causal edges must be earned: identity, causal, association, hypothesis. A causal edge needs a claim card. The graph is acyclic in time; feedback loops are lagged.
- A state is a rule or an estimated regime. Regimes report filtered probabilities. Smoothed probabilities are hindsight and never state records.
- Forecasts start from four benchmarks and carry 80% and 95% intervals.
- Every rule or model test is logged in `rule_trial` before the result is seen. Thresholds are frozen. Overlapping outcomes are purged and embargoed.
- Past state reads use only data published by that date. US vintages can be backfilled from the Philadelphia Fed RTDSM where covered; elsewhere own vintages start on the first run.

## Domain rules (docs/10)

- Edges climb a ladder with written tests: hypothesis to association to causal. The ladder ranks claims by what they can support, not the order of discovery: a causal story enters as a hypothesis. Demotion is allowed and recorded.
- China credit is a flow: the credit impulse is the change in the 12-month flow of credit over GDP. TSF is read by composition. The external balance is saving minus investment.
- Nigeria has a structural break register. Rules are scored only on the post-break sample; below 24 monthly observations a state is provisional.
- Every state record states its ragged edge. Every release records first value and surprise. No nowcasting model in v0.
- Forward curves and forwards are break-even, not expectations. Total return equals carry plus capital gains.
- Oil is three shocks, not one price. Cocoa uses the same storage logic and the ICCO quarterly source.
- Valuation is currency-consistent, with no double-counted country risk. Crypto valuation is a scenario, not a target price.
- Stablecoins are a separate crypto class and a Nigeria FX context series. No stablecoin state input in Stage 1.

## Rates rules (docs/11)

- Two axes for every curve move: name the pair and both directions (yields up or down, spread wider or narrower). One word is never enough.
- Attribution before interpretation: decompose a nominal move into real and breakeven before reading it. Same test on the real, breakeven, and forward curves.
- The long end is not a policy forecast: long yields equal expected short rates plus term premium. State the model and vintage.
- Regime labels are descriptive: bull, bear, steep, and flat say what happened. The macro reading is a hypothesis until tested.
- Risk translation is arithmetic: a claim about a move at one maturity states DV01 or key-rate exposure. A transmission to another asset is an association at best.
- A forward carries a basis: forward equals interest differential plus a basis, and the basis is a price of funding scarcity, not an expectation.

## Interaction rules (docs/03, D39)

- Charts stay 2D SVG in Observable Plot. Tooltips, crosshairs, pinning, keyboard and touch focus, and linked highlighting are a Svelte layer over the figure.
- Every tooltip shows the same record as the chart footer for one point: value, units, date, status, source, series ID, vintage, transform.
- Every tooltip carries explanations: a plain line and a how-to-read line from `config/glossary.yaml`, with the technical definition and provenance behind one expander. A technical term without a glossary entry fails the build.
- No three.js in v0. One lazy-loaded three.js view may come later, only for a genuinely 3D visual and only after its 2D version exists.
- Nothing lives only in a tooltip: every chart keeps a text or table equivalent.

## Run it

```bash
# Python pipeline (from Macro_Desk/)
.venv/Scripts/python.exe -m desk.cli build      # init, fetch, derive, rules, export, ledger
.venv/Scripts/python.exe -m desk.cli rules      # re-evaluate the state rules only
.venv/Scripts/python.exe -m pytest -q           # 15 tests

# Site (from Macro_Desk/site/)
npm install
npm run dev                                     # local dev server
npm run build && npm run preview                # built site at http://localhost:4173
```

BEA key: create `Macro_Desk/.env` with one line, `BEA_API_KEY=your_key_here`. The file is gitignored and the pipeline reads it automatically. Never paste the key into a chat or commit it. With the key set, real GDP and core PCE load on the next `build`; without it those two series show as missing and the inflation tile reads 2 of 3 gauges. Check the setup with `.venv/Scripts/python.exe -m desk.cli doctor`.

Daily accuracy needs no manual downloads: `desk build` fetches every source itself (including the NY Fed ACM Excel), and unchanged content is deduplicated by hash. Run it daily for market series, weekly for macro releases. The ACM file is cumulative and 5.4 MB gzipped, so only the newest ACM snapshot is kept (older ones are pruned after each fetch when no observation references them).

In cmd.exe use backslashes: `.venv\Scripts\python.exe -m desk.cli doctor`.

## Scheduler

- `scripts/run_desk.bat` runs the full daily build and appends to `data/scheduler.log`.
- A WorkBuddy automation named "Macro Desk daily build" runs it every day at 08:30 and reports the five labels.
- Optional OS-level task (runs without WorkBuddy open). Run once in cmd.exe:
  `schtasks /Create /TN "MacroDesk Daily" /TR "\"C:\Workbench\Tobi\Journal\Manual\Class\Macro_Desk\scripts\run_desk.bat\"" /SC DAILY /ST 08:30 /F`
  Remove with `schtasks /Delete /TN "MacroDesk Daily" /F`.

## Deploy

Repo: `github.com/Oluwatob1loba/Lapis` (public). `.github/workflows/pages.yml` builds `site/` with Node 22 and deploys it to GitHub Pages on every push to `main`. The local store (`data/`), `.env`, `node_modules` and `dist` are gitignored; only the exported derived JSON in `site/public/data/` is committed.

## Next steps

1. Stage 1 follow-ups: claim cards for the US edges, RTDSM backfill, revision-sensitivity comparison, naive benchmark bands, Playwright smoke tests, GitHub Pages deploy.
2. Then China, Nigeria, commodities, assets, in that order.
