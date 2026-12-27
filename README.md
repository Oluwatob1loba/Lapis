# Lapis

A macro dashboard for state awareness. For whatever is in focus (an economy, a yield, a currency, a commodity, an asset) it gives a credible, traceable, unbiased picture of what is going on: what it is, where it stands, which way it is moving, what it is made of, what is moving it, how sure we are, and what is already priced in.

It does not tell you what to do. It makes you prepared to decide.

The whole-product definition is `LAPIS_WHOLE_PRODUCT_RETURN.zip` (27 December 2026, 11 files plus `graph.json`). It sets out 40 pages, 33 rules and 20 build steps from this repo to v1.0. The build is at step 5: the US board, six US tile rules, the US rate complex page, and the primary Fed, DOL and TIC routes are built. China, Nigeria, commodities and assets are defined and next.

## Where the dashboard stands

| Piece | Problem defined | Built |
|---|---|---|
| United States macro | yes, v1.0 | yes, first working version |
| China macro | yes, v1.0 | no |
| Nigeria macro | yes, v1.0 | no |
| Commodities (oil and cocoa) | yes, v1.0 | no |
| Assets (US equities, NGX equities, crypto) | yes, v1.0, with the boundary | no |

The US board on 24 December 2026 reads: Growth and slack Expanding, Inflation Rising, Policy and liquidity Tightening with Ample liquidity (window: 10.2 years), External Strengthening / High (not stale), Market pricing Range-bound. These are headlines. The state is the full read behind them.

## What the dashboard shows today (US)

- **Board state table**: three places (United States, China, Nigeria) as rows and the five state tiles as columns. The US row is live and each cell links to its object page; China and Nigeria read "Not built". Below the table: the four strip objects (Oil, Cocoa, BTC, ETH), the eight other objects, what came out in the last seven days and what is due in the next seven days. No ranking: pins live in the browser only and are never presented as the desk's view.
- **US rate complex** (the first live object page): the whole complex, not one yield. Policy rate and path, bill and front end, the curve to 30 years, real yields, breakevens, ACM term premium and risk-neutral yields, spreads and curvature, Treasury auctions, and the cross-checks. It answers the seven questions, shows every leg with its status (present, derived, missing with the reason), lists the pre-registered read-change flags, and reports how the rule scores against naive benchmarks. The 10-year is the anchor view inside it.
- **Place homes**: one page per place with a row per object, the columns "where it stands", "which way it is going" and "how sure we are", and a small drawing of the links inside the place with the same links as text.
- **Not built pages**: the 26 planned object pages show the eight questions, the question 1 copy, the planned legs and the build step. No rule and no data are published for them yet.
- **Reference pages**: how the desk works, rules and their record, links between things, what is due and what came out, sources and gaps, words, take the data, make your own.
- **Curve panel**: the ten curve pairs and the curve regime, inside the rate complex page.
- **Edges and claim cards**: the twelve links behind the US reading. Six are arithmetic identities; six are hypotheses, each with a written claim card (mechanism, a prediction that can fail, what would count against it, test window, confounders, why not causal yet). No edge is causal: a causal label needs a design.
- **Release ledger**: every release with its first value and surprise against the benchmark.
- **Glossary**: every technical term in plain words, how to read it, and the precise definition.

What v1.0 adds next: the six remaining US object pages, then China, Nigeria, oil, cocoa, BTC and ETH through the same object template driven by config. Every object page opens with eight plain sentences (the seven questions, then what would change the read), followed by the evidence. The US rate complex is the only object page live today; 40 of its 41 legs are present, and Credit spreads is a named gap.

Data comes from official free sources (US Treasury, NY Fed, Treasury DTS, BLS, BEA, DOL, Treasury FiscalData). The daily build fetches everything itself. Missing data is shown as missing, and missing legs of an object are named with the reason.

What the benchmark check says (24 December 2026): the labels are persistent and lagging. Repeating last month's label is right in 53 to 91 percent of months, so a rule earns its keep only when it flips. After a flip, the feature moved the same way three months later in 17 to 44 percent of cases, against a chance rate of 32 to 39 percent with 90 percent ranges. The rate complex rule repeats last month's label 88 percent of the time, and after a label change the 10y moved the same way three months later 52.0 percent of the time, against a chance rate of 51.2 percent (n = 25). Read plainly: labels describe the present. They carry no reliable information about the next three months. No threshold was tuned to improve these numbers.

## Reuse and licence

The code and the docs are under the MIT licence (see `LICENSE`). You can copy this repo and adapt it to your own country, your own series, or your own rules. Keep the copyright notice.

The licence covers the code, not the data. The dashboard fetches public data on your machine under each agency's own terms, and the local store is never committed. Nothing from ICCO is redistributed here; cocoa data stays citation-only until decided otherwise.

## Run it

```bash
# Python pipeline (from Macro_Desk/)
.venv/Scripts/python.exe -m desk.cli build      # init, fetch, derive, rules, export, ledger
.venv/Scripts/python.exe -m desk.cli rules      # re-evaluate the state rules only
.venv/Scripts/python.exe -m pytest -q           # 55 tests

# Site (from Macro_Desk/site/)
npm install
npm run dev                                     # local dev server
npm run build && npm run preview                # built site at http://localhost:4173
```

BEA key: create `Macro_Desk/.env` with one line, `BEA_API_KEY=your_key_here`. The file is gitignored and the pipeline reads it automatically. Never paste the key into a chat or commit it. With the key set, real GDP and core PCE load on the next `build`; without it those two series show as missing and the inflation tile reads 2 of 3 gauges. Check the setup with `.venv/Scripts/python.exe -m desk.cli doctor`. In cmd.exe use backslashes.

Daily accuracy needs no manual downloads: `desk build` fetches every source itself (including the NY Fed ACM Excel), and unchanged content is deduplicated by hash. Run it daily for market series, weekly for macro releases. The ACM file is cumulative and 5.4 MB gzipped, so only the newest ACM snapshot is kept.

## Deploy

Repo: `github.com/Oluwatob1loba/Lapis` (public). `.github/workflows/pages.yml` builds `site/` with Node 22 and deploys it to GitHub Pages on every push to `main`. The local store (`data/`), `.env`, `node_modules` and `dist` are gitignored; only the exported JSON in `site/public/data/` is committed.

## Scheduler

- `scripts/run_desk.bat` runs the full daily build and appends to `data/scheduler.log`.
- A WorkBuddy automation named "Macro Desk daily build" runs it every day at 08:30.
- Optional OS-level task (runs without WorkBuddy open). Run once in cmd.exe:
  `schtasks /Create /TN "MacroDesk Daily" /TR "\"C:\Workbench\Tobi\Journal\Manual\Class\Macro_Desk\scripts\run_desk.bat\"" /SC DAILY /ST 08:30 /F`
  Remove with `schtasks /Delete /TN "MacroDesk Daily" /F`.

## Folder map

- `docs/00_problem_definition_v1.md` - problem definition v1.0, the front door: state awareness, the seven questions, the standards, and the per-piece definitions.
- `00_problem_definition.html` - Stage 0 brief v0.5 (superseded for the product definition by docs/00_problem_definition_v1.md). Visual, self-contained.
- `01_stack_blueprint.html` - Round 3 visual blueprint: stack, data flow, provenance, US slice, stages.
- `02_method_layer.html` - Method layer visual summary: seven changes, edge evidence ladder, state kinds, vintage replay, trial log.
- `03_domain_sources.html` - Domain layer visual summary: nine changes, promotion test, China credit flow, Nigeria break timeline, oil shocks, stablecoins.
- `04_rates_and_explanations.html` - Round 3.8 visual summary: four rates blocks, four curve regimes, the risk curve, the basis, and a tooltip with its explanation lines.
- `05_round4_state_rules.html` - Round 4 visual summary: the five US tile rules, thresholds, the curve classifier, the 12 edges, the checklist, and the scenario register.
- `docs/` - the written record: state variable framework (`02`), visualization and provenance (`03`), graph engineering (`04`), book and source notes (`05`), adversarial review (`06`), R&D log (`07`), stack and build plan (`08`), method sources (`09`), domain sources (`10`), rates layer (`11`), US state rules (`12`), rate complex object (`13`).
- `config/glossary.yaml` - one entry per technical term (43 terms): plain line, how-to-read line, technical line. Every tooltip reads from it.
- `config/graph/edges.yaml` and `config/graph/claims/` - the twelve US edges and the six rung 0 claim cards, hashed and validated.
- `config/series/US.toml` - US series registry: 64 series, including the rate complex legs, the parallel Fed H.4.1, Fed H.10, DOL claims and Treasury TIC routes, and derived feature series, each with source, adapter, store policy, revision class and vintage source.
- `config/holidays.toml` - US release holidays used to move expected release dates past weekends and closures.
- `STATE.md` and `BUILD_HANDOFF.md` - current build state and the next step.
- `desk/` - Python package: schema, config, snapshot store, source adapters, derived series, state rules, release ledger, export, CLI.
- `tests/` - pytest suite for the rules, curve classifier, store, freeze check and glossary.
- `data/` - local system of record: `desk.sqlite` and content-addressed raw snapshots in `data/raw/` (not committed).
- `site/` - Vite + Svelte 5 + Observable Plot front end. `site/public/data/` holds the exported JSON the site reads; `site/dist/` is the built site.
- `research/` - candidate sources, verified access facts, corpus index, Global Flows link list and per-link outcomes.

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
- Neutral headlines. No buy or sell colours. A headline is not the state; the state read is the seven-question vector.
- Do not overweight oil in Nigeria. Cocoa is required but is not a primary Nigeria macro driver.
- Missing data is shown as missing. No silent interpolation.
- Local only, free public sources, no paid feeds in v0. Free API keys only, kept in a local `.env`.
- The front page groups objects into domains for navigation. That is a menu, not a state count. No desk-chosen top five; the user pins what matters to them.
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

## Build log

The US piece was built in stages: problem definition (Stage 0), stack and source access, method, domain and rates sources, the US state rules (Round 4), then the build itself (Stage 1). The running record, with what was built, what is still open, and the open questions, is in `docs/07_r_and_d_backlog.md`.

Still open for the US: the six remaining US object pages, RTDSM vintage backfill, revision-sensitivity comparison, primary adapters for the broad dollar, golden values, and the full reference pages.

Next: step 9, US inflation, then policy, then growth. Then the remaining US objects, China, Nigeria, commodities, assets, in that order. The definition is done, so these are execution, not definition rounds.
