# Lapis

A macro desk for state awareness, built from free public data. For whatever is in focus (an economy, a yield, a currency, a commodity, an asset) it shows what is going on: what it is, where it stands, which way it is moving, what it is made of, what is moving it, how sure we are, and what would change the read.

It does not tell you what to do. It does not forecast. It makes you prepared to decide.

## Where the desk stands

| Piece | Defined | Built |
|---|---|---|
| United States macro | yes | 2 of 7 object pages live: rate complex, inflation. Growth, policy, balance sheet, external and equity backdrop are defined, with data and rules, and their page layouts come next |
| China macro | yes | maps and page frames for all 8 objects; figures not built |
| Nigeria macro | yes | maps and page frames for all 8 objects; figures not built |
| Commodities (oil, cocoa) | yes | maps and page frames; figures not built |
| Assets (BTC, ETH; US and NGX equities) | yes | maps and page frames for BTC and ETH; figures not built |

Every object page shows its map before its figures exist: 27 maps drawn from one shared library of 123 boxes and 186 links. A page with no stored figures shows its box as "No figure yet" and its page as "Not built". No number is invented.

## What the site shows today

- **The board** (`#/`): three places as rows, the five state tiles as columns. The US row is live; each cell links to its page and, on hover or focus, fills a side card with the box at the head of that page. Below: the four strip objects (oil, cocoa, BTC, ETH), the other objects, what came out in the last seven days and what is due in the next seven days. No ranking: pins stay in the browser.
- **Four place homes** (`#/us`, `#/cn`, `#/ng`, `#/global`): the map component, with one box per page in that place plus the outside boxes that feed it, then the table of three questions.
- **Two live object pages**:
  - **US rate complex** (`#/us/rates`): the whole complex, not one yield. Policy rate and path, bill and front end, the curve to 30 years, real yields, breakevens, term premium, spreads, Treasury auctions and the cross-checks. The 10-year is the anchor. 40 of 41 legs are present; credit spreads is a named gap.
  - **US inflation** (`#/us/inflation`): the inflation vector, its gauges and its gaps. 13 of 16 legs are present; three gaps are named, and the missing October 2025 figures are shown as a gap.
  Each live page opens with the map (boxes as buttons, lines marked arithmetic or theory, a side card, and "suppose it rises / suppose it falls", which moves arrows and never numbers), then the seven questions plus "what would change this read", then engines in tabs: What-if lab, Curve through ten years, Split, Rules, Links, Data, and Time and revisions on inflation.
- **25 not-built object pages**: each shows its map, the eight questions answered "Not built", the planned legs and the build step. No rule and no figure are published for them.
- **Links across the desk** (`#/links`): 27 pages as boxes, a line where a link crosses from one page's home to another (83 links between 68 pairs of pages), and below it every one of the 186 links with its reason, what would prove it wrong, delay, source and, where one exists, its claim card.
- **Reference pages**: how the desk works, rules and their record, links, what is due and what came out, sources and gaps, words, take the data, make your own.

## How it reads

- Neutral words only. No advice, no signals, no forecasts. No red and no colour for direction: direction is an arrow and a word.
- Missing, late, provisional, short-history, closed-series and not-built are states, not blanks to fill. No silent filling and no interpolation.
- Every link says what standing it has: arithmetic (always true) or theory (not yet tested). A theory link stays dotted until a trial supports it.
- Rule thresholds and hashes are frozen before their results are seen. The Rules page prints each rule, its version, its hash and its record.
- Rule hashes are checked at every test run.

## Run it

```bash
# Python pipeline (from the repo root)
python -m desk.cli build      # init, fetch, derive, rules, export
python -m desk.cli rules      # re-evaluate the state rules only
python -m pytest -q           # 128 tests

# Site (from site/)
npm install
npm run dev                   # local dev server
npm run build && npm run preview
```

On Windows with a virtual environment, use `.venv\Scripts\python.exe` in place of `python`.

BEA key: create `.env` in the repo root with one line, `BEA_API_KEY=your_key_here`. The file is gitignored and the pipeline reads it automatically. With the key set, real GDP and core PCE load on the next build; without it those two series show as missing. Check the setup with `python -m desk.cli doctor`.

Daily accuracy needs no manual downloads: `desk.cli build` fetches every source itself, and unchanged content is deduplicated by hash. Run it daily for market series and weekly for macro releases. The term premium file is cumulative, so only the newest snapshot is kept.

## Deploy

Repo: `github.com/Oluwatob1loba/Lapis` (public). `.github/workflows/pages.yml` builds `site/` with Node 22 and deploys it to GitHub Pages on every push to `main`. The local store (`data/`), `.env`, `node_modules` and `site/dist` are gitignored; the exported JSON in `site/public/data/` is committed.

## Scheduler

`scripts/run_desk.bat` runs the full build and appends to `data/scheduler.log`. On Windows, register it once in Task Scheduler to run daily at 08:30, using the full path of `scripts/run_desk.bat` in your clone:

```
schtasks /Create /TN "Lapis daily build" /TR "\"<full path to your clone>\scripts\run_desk.bat\"" /SC DAILY /ST 08:30 /F
schtasks /Delete /TN "Lapis daily build" /F
```

## Folder map

- `docs/` - the written record: problem definition (`00`), state variable framework (`02`), visualization and provenance (`03`), graph engineering (`04`), book and source notes (`05`), adversarial review (`06`), R&D log (`07`), stack and build plan (`08`), method sources (`09`), domain sources (`10`), global flows (`11`), US state rules (`12`), rate complex (`13`), and `ADD_A_PAGE.md` (add a box, a link or a page).
- `00_problem_definition.html` to `05_round4_state_rules.html` - visual summaries from earlier design rounds.
- `config/library/` - the shared library: `nodes.toml` (123 boxes), `links.toml` (186 links), `pairs_breaks.toml` (China pairs, Nigeria breaks).
- `config/objects/` - one TOML per object page: columns, links, engines, eight lines.
- `config/graph/` - the twelve US edges and six rung 0 claim cards, hashed and validated.
- `config/series/US.toml` - US series registry: source, adapter, store policy, revision class and vintage source.
- `config/holidays.toml` - US release holidays used to move expected release dates past weekends and closures.
- `config/glossary.yaml` - one entry per technical term: plain line, how-to-read line, technical line.
- `STATE.md` - what is built and true on disk today. `BUILD_HANDOFF.md` - how the build continues.
- `desk/` - Python package: schema, config, snapshot store, source adapters, derived series, state rules, release ledger, export, engines, CLI.
- `tests/` - pytest suite: rules, curve classifier, store, freeze checks, pages, engines, restyle.
- `data/` - local system of record: `desk.sqlite` and content-addressed raw snapshots (not committed).
- `site/` - Vite + Svelte 5 front end. `site/public/data/` holds the exported JSON the site reads; `site/dist/` is the built site.
- `research/` - candidate sources, verified access facts, corpus index, Global Flows link list and route test samples.

## Scope

- Macro: United States, China, Nigeria as three separate country models, in that order. US first.
- Equities: US listed and NGX. Crypto: BTC and ETH, through a registry. FX: NGN only, inside the Nigeria model. Commodities: oil and cocoa.
- Horizon: 3, 6 and 12 months. Weekly macro refresh, daily market prices.

## Non-negotiable rules

- No signals, no forecasts presented as facts, no charting platform, no execution.
- Provenance on everything: source, series ID, as-of, vintage, transform, status.
- Primary agencies are the system of record. FRED and ALFRED are ephemeral research tools, never stored. No FRED levels in the public repo.
- Neutral headlines. No colour for direction. A headline is not the state; the state read is the seven-question vector.
- Missing data is shown as missing. No silent interpolation.
- Local only, free public sources, no paid feeds. Free API keys only, kept in a local `.env`.
- The user pins what matters to them. There is no desk-chosen top five.
- Every variable carries a channel tag: earnings, discount_rate, risk_appetite or context.

## Method rules (docs/09)

- Causal edges must be earned: identity, causal, association, hypothesis. A causal edge needs a claim card. The graph is acyclic in time; feedback loops are lagged.
- A state is a rule or an estimated regime. Regimes report filtered probabilities. Smoothed probabilities are hindsight and never state records.
- Forecasts start from four benchmarks and carry 80% and 95% intervals.
- Every rule or model test is logged before the result is seen. Thresholds are frozen. Overlapping outcomes are purged and embargoed.
- Past state reads use only data published by that date. US vintages can be backfilled from the Philadelphia Fed RTDSM where covered; elsewhere own vintages start on the first run.

## Domain and rates rules (docs/10, docs/11)

- Edges climb a ladder with written tests: hypothesis to association to causal. A causal story enters as a hypothesis. Demotion is allowed and recorded.
- China credit is a flow: the credit impulse is the change in the 12-month flow of credit over GDP. TSF is read by composition. The external balance is saving minus investment.
- Nigeria has a structural break register. Rules are scored only on the post-break sample; below 24 monthly observations a state is provisional.
- Every state record states its ragged edge. Every release records first value and surprise. No nowcasting model in v0.
- Forward curves and forwards are break-even, not expectations. Total return equals carry plus capital gains.
- Oil is three shocks, not one price. Cocoa uses the same storage logic and the ICCO quarterly source.
- Valuation is currency-consistent, with no double-counted country risk. Crypto valuation is a scenario, not a target price.
- Stablecoins are a separate crypto class and a Nigeria FX context series. No stablecoin state input in v1.
- Two axes for every curve move: name the pair and both directions (yields up or down, spread wider or narrower). One word is never enough.
- Attribution before interpretation: decompose a nominal move into real and breakeven before reading it.
- The long end is not a policy forecast: long yields equal expected short rates plus term premium. State the model and vintage.
- Regime labels are descriptive: bull, bear, steep and flat say what happened. The macro reading is a hypothesis until tested.
- Risk translation is arithmetic: a claim about a move at one maturity states DV01 or key-rate exposure. A transmission to another asset is an association at best.
- A forward carries a basis: forward equals interest differential plus a basis, and the basis is a price of funding scarcity, not an expectation.

## Licence

The code and the docs are under the MIT licence (see `LICENSE`). You can copy this repo and adapt it to your own country, your own series or your own rules. Keep the copyright notice.

The licence covers the code, not the data. The desk fetches public data on your machine under each agency's own terms, and the local store is never committed. Nothing from ICCO is redistributed here; cocoa data stays citation-only until decided otherwise.

`research/` is the background source record: the link inventory, access checks and captured source bodies used to write the method and domain notes and to adopt the shared link library. Every page footer states that no claim is laid to third-party figures, source text or research material, and that rights remain with their publishers.
