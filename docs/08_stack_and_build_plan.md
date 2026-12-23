# Stack and Build Plan

Status: Round 3, 22 December 2026. This is the from-scratch stack for the Macro Desk. It supersedes the earlier "reuse the portfolio stack" answer (D5) and feeds the Stage 1 build. Stage 1 (US skeleton) was built on 23 December 2026; see docs/07 for the built and pending items.

Owner directives recorded for this round: build from scratch; publish some of this online; first module is the United States, then China, then Nigeria; the desk is for market environment understanding and state awareness, not for locking onto one asset; stop rule deferred.

---

## 0. The whole system in one paragraph

A local Python pipeline pulls free public data from primary agencies, stores every raw response as an immutable content-addressed file, and writes clean rows into one SQLite database. Every value carries its source, series ID, observation date, publication date, retrieval time, and vintage status. Derived series and state labels are computed by versioned rules, and the evidence behind each label is frozen with it. The pipeline exports small, sorted JSON files. A static Svelte site reads those files and renders statistical charts with provenance footers. The site runs locally on 127.0.0.1 and deploys to GitHub Pages. There is no server, no cloud database, no orchestration platform, no graph database, and no paid service.

---

## 1. Constraints that picked the stack

| Constraint | Consequence for the stack |
|---|---|
| Windows 11 laptop, i7-1355U, 16 GB RAM, integrated GPU | CPU-light pipeline, no local models, no heavy background services, memory under a few hundred MB. |
| Tiny data: tens of series, a few thousand rows each | A single SQLite file is plenty. No data warehouse, no Spark, no DuckDB requirement. |
| One maintainer (an AI agent) and one non-programmer owner | Few moving parts, standard libraries, explicit configs, loud failures, one command to run everything. |
| Provenance is non-negotiable | Bitemporal observation table, immutable raw snapshots, frozen state evidence, deterministic exports. |
| Graph engineering as an undercurrent | Declared pipeline DAG in config plus a `run` table for lineage; typed causal edges in SQL tables. No graph database. |
| Publish online without leaking licensed data or keys | Raw data and the database stay local and gitignored. Only derived JSON and the built site are published. Secrets stay in a local `.env`. |
| Visual means statistical | Observable Plot renders histograms, bands, contributions, scatter, heatmaps, and small multiples as SVG. |

---

## 2. Stack decision

| Layer | Choice | Version observed 22 Dec 2026 | Why | Rejected |
|---|---|---|---|---|
| Python runtime and packages | Python 3.14 managed by `uv` | Python 3.14.11, uv 0.14.x | One tool replaces pip, venv, and pip-tools. Lockfile gives reproducible builds. `uv run desk ...` is the single entry point. | Python 3.12 or 3.13 (security-only branches), plain pip plus venv, conda. |
| Storage | SQLite, single file, STRICT tables, JSON1 | stdlib `sqlite3` | Zero dependency. Append-only rows fit the bitemporal model. No server. No file-format churn. Easy backup and inspection. | DuckDB 2.x (forward-only file format, extra dependency, analytics not needed at this size), Postgres (server), Parquet-only (no transactions). |
| Raw storage | Content-addressed gzip files under `data/raw/` | n/a | Bytes are kept exactly as received. A SHA-256 hash names the file. Re-fetching identical bytes is recorded, not rewritten. | Database blobs, overwriting raw with cleaned data. |
| HTTP and parsing | `httpx`, stdlib `json`, `csv`, `tomllib`, `gzip`, `hashlib`; `openpyxl` for XLSX and `xlrd` for legacy XLS | current | Small dependency set. Excel readers are needed for NY Fed ACM (legacy XLS) and World Bank Pink Sheet (XLSX). | pandas, requests-html, heavyweight scraping stacks. |
| Pipeline runner | `desk` CLI with a TOML-declared DAG | own code, about 200 lines | Fetch, validate, derive, state, export are explicit steps. Each run is logged. Failures are isolated. Debuggable in one file. | Airflow (needs WSL2 on Windows), Prefect, Dagster (server and metadata database for no gain). |
| Scheduling | Manual `desk refresh`; optional Windows Task Scheduler wrapper | n/a | Weekly macro refresh does not need a daemon. A `.cmd` wrapper avoids Task Scheduler quoting bugs. | Always-on scheduler service. |
| Frontend | Vite + Svelte 5 + hash router, built to static files | Node 26 LTS (26.15.x), Vite 8.x, Svelte 5.x | Declarative state for country -> cockpit -> variable. Component tests are possible. Static output deploys anywhere. | SvelteKit (server concepts not needed), Astro (content-first, no state help), no-build HTML plus ES modules (hand-rolled DOM, no component tests), React (more boilerplate for the same result). |
| Charts | Observable Plot | 0.6.x | Grammar of graphics covers every chart in the spec. SVG keeps the provenance footer inside the same figure, selectable and printable. Small bundle. Accessible with aria labels and figcaptions. | ECharts (362 KB gzipped, canvas opaque, kept as fallback if linked brushing becomes central), Vega-Lite (larger), hand-written D3 (more code for the same marks), three.js (3D WebGL engine, no gain for 2D statistical charts; see docs/03 section 4.1). |
| Tooltips and interaction | Svelte layer over the figure, HTML tooltips, crosshair, pinning, linked highlighting | current | Tooltips are DOM elements with text and provenance whatever draws the chart. One shared tooltip component for every chart. Keyboard and touch use the same content. Full rules in docs/03 section 4.1. | three.js (D39: not for v0 charts), chart-library built-in tooltips (they cannot show provenance records). |
| Tests | pytest with recorded HTTP fixtures; Playwright smoke tests | pytest current, Playwright 1.66.x | Pipeline tests run offline and deterministically. Three browser smoke tests catch blank pages, console errors, and broken deep links. | Vitest (numeric logic lives in Python), end-to-end suites that need live APIs. |
| Publishing | GitHub Pages via Actions; `desk serve` for local preview | Actions `deploy-pages` | Free, static, versioned. The workflow deploys committed artifacts and holds no API keys. | Vercel, Netlify, any backend host. |

Deliberately not installed: Docker, a graph database, dbt, an orchestration platform, a cloud backend, a local LLM, a paid data feed, a browser automation stack for scraping in v0, three.js (D39: no 3D engine in v0; a single lazy-loaded view may come later for a genuinely 3D visual).

---

## 3. System shape

```
config/                         data/ (gitignored)              web/ (static site)
  sources.toml                    raw/<source>/<endpoint>/        src/ (Svelte + Plot)
  series/US.toml                    <sha256>.gz                   public/data/ (exported JSON)
  pipeline.toml                   desk.db (SQLite)                dist/ (built site)
  rules/US/*.yaml                 export/ (staging)                   |
  graph/US.yaml                                                         v
        |                                                         GitHub Pages
        v
  +-----------+    +-----------+    +-----------+    +-----------+    +-----------+
  |  fetch    | -> | validate  | -> |  derive   | -> |   state   | -> |  export   |
  +-----------+    +-----------+    +-----------+    +-----------+    +-----------+
        |                |                |                |                |
        v                v                v                v                v
   raw snapshot     observation       derived series    state_rule      JSON files
   + snapshot row   bitemporal rows   + input hashes    + state_record  + manifest
```

Commands:

- `desk doctor` checks Python, Node, SQLite, file permissions, and network reachability.
- `desk refresh` runs fetch -> validate -> derive -> state -> export for the configured country.
- `desk serve` serves `web/dist` on 127.0.0.1:8765 for offline local viewing.
- `desk export` rebuilds JSON from the database without fetching.
- `desk states --explain <rule>` prints a rule and the evidence behind the current label.
- `pytest -q` runs the pipeline test suite. `npm run test:e2e` runs the browser smoke tests.

---

## 4. Data model and provenance

### 4.1 Three times

Every economic fact has three times. Keeping them separate is the core of the provenance layer.

| Time | Field | Meaning |
|---|---|---|
| Valid time | `obs_date` | The date or period the value describes. |
| Publication time | `published_at` | The date that value, in that form, became public. |
| Transaction time | `retrieved_at` | When the desk first learned the value. |

A vintage is the set of values as they stood on a publication date. It is stored as a sparse set of change events, not as a full copy of the matrix. A revision inserts a new row for the same `obs_date` with a later `published_at`. Nothing is updated in place.

An "as of" query is:

```sql
SELECT value
FROM observation
WHERE series_id = ? AND obs_date = ? AND published_at <= :T
ORDER BY published_at DESC
LIMIT 1;
```

"Latest" is the same query with today's date, exposed as the view `v_latest`.

Publication source is labelled on every row: `source_reported` (the agency published a release date), `provider_estimated` (a provider inferred the date), `vintage_snapshot` (the date is the provider's vintage date, an upper bound on availability), or `desk_snapshot` (the desk only knows when it first fetched the value). For China and Nigeria, most rows will be `desk_snapshot`, so the interface says "known to this desk since", not "released". For US series backfilled from the Philadelphia Fed Real-Time Data Set, rows carry `vintage_snapshot` until an agency release date is known.

### 4.2 Tables

Thirteen tables and three views. Names are fixed for Stage 1. The thirteenth table, `rule_trial`, is required by the method layer in docs/09.

| Table | Key columns | Purpose |
|---|---|---|
| `source` | `source_id`, `name`, `base_url`, `policy`, `terms_url`, `terms_inherited_from`, `attribution`, `rate_limit_note` | One row per source. `policy` is `ephemeral` or `persist`. The exporter gate and store writer read this table rather than a hardcoded vendor list. Public redistribution is a separate per-series flag. |
| `series` | `series_id`, `title`, `source`, `source_series_id`, `units`, `freq`, `seasonal_adj`, `channel`, `board_tile`, `vintage_mode`, `vintage_source`, `revision_class`, `publication_source`, `redistributable`, `allow_gaps`, `check_kind`, `plausible_ratio`, `ratio_floor`, `allow_level_shift`, `license`, `breaks`, `notes` | Registry of what the desk tracks. `channel` is earnings, discount_rate, risk_appetite, or context. `vintage_mode` is `archive` or `snapshot_only`. `vintage_source` names a provider vintage archive where one exists (for example `philfed_rtdsm:ROUTPUT`). `revision_class` is `never`, `routine`, `benchmark`, or `unknown`. `breaks` lists the structural break ids from `config/breaks/` that touch the series; a rule or historical claim that spans one without a split fails validation. `redistributable` defaults to deny. `allow_gaps` caps tolerated missing values per refresh. `check_kind` is `ratio` for positive levels or `sigma` for series that can cross zero. `plausible_ratio` sets the ratio band (default 0.2 to 5.0); `ratio_floor` switches to a difference check near zero. `allow_level_shift` names a reviewed event that may exceed the band. |
| `series_route` | `series_id`, `source`, `role`, `priority`, `note` | Routes for one series. `role` is `system_of_record`, `mirror`, `discovery`, or `convenience_readonly`. BLS primary is system of record; DBnomics BLS is a quota-free mirror; FRED is discovery. `convenience_readonly` is an ephemeral FRED series whose derived state may be published but whose level is never stored or exported. The exporter takes the highest-priority route that succeeded and the footer records which route produced the number. |
| `snapshot` | `snapshot_id`, `content_sha256`, `source`, `endpoint`, `url_redacted`, `request_fingerprint`, `request_params`, `fetched_at`, `http_status`, `attempts`, `content_type`, `bytes`, `vintage_date`, `parser_version` | One row per fetch of a persistent source. Points to the immutable raw file. API keys are redacted in the store layer before any URL, log line, or fixture is written. |
| `observation` | `series_id`, `obs_date`, `published_at`, `value`, `value_status`, `footnote`, `origin`, `snapshot_id`, `run_id`, `retrieved_at`, `transform_id` | Bitemporal values. Primary key includes `series_id`, `obs_date`, `published_at`, `origin`, `transform_id`. `value` is nullable. `value_status` is `ok`, `missing`, `footnote`, or `preliminary`. `origin` is observed, derived, or estimated. |
| `run` | `run_id`, `node_key`, `started_at`, `status`, `input_hashes`, `output_hash`, `code_version`, `row_count`, `error` | Observed lineage for every pipeline node. `code_version` is the git commit plus a dirty flag. |
| `ingest_overrides` | `stage`, `series_id`, `obs_date`, `metric`, `scale`, `reason` | One row whenever a reviewed level shift exceeds the validator. `stage` is `ingest` or `derive`, so a derived series never inherits a raw series' exception. Licence exceptions such as the claims route are recorded in `series_route.role`, not here. |
| `fetch_budget` | `source`, `window_start`, `queries_used`, `queries_limit`, `note` | Tracks free-tier quota (for example BLS 25 or 500 queries per day) so the runner can refuse a fetch before it burns quota. |
| `state_rule` | `rule_id`, `version`, `definition_sha256`, `state_kind`, `inputs`, `formula`, `thresholds`, `window`, `label_map`, `model_ref`, `effective_from`, `notes` | Immutable rule versions. `state_kind` is `rule` or `latent`. `model_ref` points to a model spec for latent rules. A change creates a new version. |
| `state_record` | `rule_id`, `rule_version`, `entity`, `as_of`, `data_cutoff`, `computed_at`, `record_kind`, `label`, `inputs_hash`, `evidence`, `rule_sha256` | Append-only state labels. `record_kind` is `rule` or `filtered`; smoothed hindsight probabilities are never state records. `data_cutoff` is the latest `published_at` among inputs and must be at or before `as_of`. Evidence is frozen inline so the label can be audited offline; for latent records it carries `p_regime`, the transition matrix, expected duration, log-likelihood, model version, and estimation window. For every record, evidence also carries `ragged_edge` (last observed period per input at `as_of`) and, where a break applies, `post_break_months` and `provisional`. |
| `rule_trial` | `trial_id`, `family`, `target`, `rule_id`, `rule_version`, `config_sha256`, `hypothesis`, `sample_start`, `sample_end`, `vintage_policy`, `break_policy`, `embargo_months`, `metrics_json`, `outcome`, `notes`, `created_at` | Append-only log of every rule, model, or edge test, written before the result is inspected. `break_policy` records which structural breaks were split on or excluded. Failures stay. Feeds trial counts and deflated metrics later. |
| `causal_node` | `node_id`, `kind`, `title`, `country` | Nodes for the causal graph. `kind` is series, concept, asset, country, or selection. |
| `causal_edge` | `edge_id`, `src`, `dst`, `edge_type`, `sign`, `lag_value`, `lag_unit`, `confidence`, `mechanism`, `evidence_refs`, `claim_ref`, `trial_id`, `promoted_at`, `promotion_ref`, `demotion_note`, `valid_from`, `valid_to`, `created_by` | Typed causal claims. `edge_type` is identity, causal, association, or hypothesis. A causal edge requires `claim_ref` to a claim card. Identity edges have null confidence and are never filtered out. Same-period edges must be acyclic; feedback edges carry a lag. `promoted_at` and `promotion_ref` record the last promotion or demotion and its trial or claim; `demotion_note` says why an edge moved down a rung. |

Views:

- `v_latest`: latest published value per series and observation date.
- `v_revision`: full outer join of two publication slices, with kinds `new`, `revised`, `withdrawn`.
- `v_stale_node`: nodes whose upstream output hash differs from the hash recorded in their last successful run.

Example observation row:

`US.S3.CPI_CORE | 2024-11-01 | 2024-12-11 | 315.493 | ok | null | observed | s_7f3a... | run_2024-12-12 | 2024-12-12T02:11Z | raw`

### 4.2a Persistence policy and vintage reality

The store layer enforces two source policies. No adapter is trusted to remember them. The policy, terms URL, and attribution are rows in the `source` table, not hardcoded vendor lists.

| Policy | Sources | What may be written |
|---|---|---|
| `ephemeral` | FRED, ALFRED | Nothing. Fetch into memory, compute, discard. No raw file, no snapshot row, no observation row. The database writer raises if an ephemeral source tries to persist. |
| `persist` | Primary agencies, US Treasury, DOL, NY Fed, Fed release files, DBnomics, World Bank, EIA | Raw gzip snapshot, snapshot row, bitemporal observation rows. DBnomics is `persist` with attribution and a per-provider terms check, used for focused queries only. |

**Public export gate.** Local persistence and public redistribution are separate decisions. Every series carries `redistributable` (default false). When true, the public JSON includes the level and derived state. When false, the export carries derived state only (percentile rank, z-score, contribution, label), never the level. The claims series is the only `convenience_readonly` series in v0 and is always derived-only. For such series, `board.json` omits the headline level and change and shows the derived percentile only, and `state_record.evidence` stores derived quantities only (percentile, breadth, momentum sign), never the raw weekly level or raw 4-week change. A guard test asserts that no raw value for a non-redistributable series appears in any exported file.

**What "bitemporal" can honestly mean in v0.** No free FRED-style source offers per-series vintage backfill for every series, and ALFRED stays ephemeral by policy. Two routes cover the gap. First, the Philadelphia Fed Real-Time Data Set (RTDSM) publishes a downloadable US vintage history from November 1965, with quarterly vintages dated the 15th of the middle month of the quarter and monthly vintages for some series such as CPI. It covers about five of the 19 US series (real GDP, payrolls, unemployment, core CPI, core PCE). RTDSM vintages are snapshots, not release dates, so the vintage date is stored as an upper bound on availability (`vintage_snapshot`). Terms of use and exact series definitions are verified before Stage 1 stores any file. Second, for every other series the rule is blanket: vintage history builds from the day the desk first runs. Each refresh appends a dated snapshot from the primary source, and `published_at` for the current value comes from the agency's release date. Views such as "what did the desk know in 2019" are impossible for uncovered series in v0, and pre-launch vintages cannot be replayed offline. ALFRED replay is offered as an explicit online-only research feature, clearly labelled "live replay, not stored", which covers that gap without storing anything. This limitation is shown in the interface, not hidden. Full method rules are in docs/09 section 6.

Rate limits shape the runner. BLS keyless allows 25 queries per day and 25 series per query, so the adapter sends one batched POST per refresh. A `QuotaExceeded` error aborts without retry because a retry burns quota. When quota runs out, the route table falls back to the DBnomics mirror. Census can return an HTML "Missing Key" page with HTTP 200, so validation checks content type and body, not only status code. A missing value from BLS (for example a "-" with an appropriations footnote) is stored as `value_status = missing` with the footnote, and a run fails validation when missing values exceed the series `allow_gaps` budget. Status mapping lives in one shared adapter module, so BLS "-" and DBnomics NA normalise the same way.

**Units and sanity checks are declared, not assumed.** Each series declares its canonical unit, scale, and check kind in `config/series/US.toml`. Values are stored in that canonical unit. Two check kinds cover the series set:

- `ratio` for positive levels: consecutive observations at the native frequency must stay inside the per-series ratio band (default 0.2 to 5.0). When the last accepted value is below a per-series floor, the check switches to an absolute difference in the canonical unit, because ratios near zero are noise.
- `sigma` for series that can cross zero (net liquidity, spreads, changes): the absolute change must stay within 8 times the median absolute deviation of the last 24 changes. Below 8 changes, or when that scale is zero, fall back to a bounded absolute difference threshold in the canonical unit, so a flat stretch followed by a jump is still checked.

The validator runs at two gates: on ingest for fetched series, and on derive for computed series such as net liquidity and the real policy gap. Both write to the same `ingest_overrides` table keyed by stage, series, and date. A genuine level shift (claims in 2020, TGA around a debt-limit episode, Fed assets in March 2020) is accepted through a reviewed `allow_level_shift` entry that writes a row recording the series, date, metric, scale, and reason, so a real event costs one config line and one log entry, not a failed refresh. The first observation and historical backfill are exempt; only newly appended values are checked. This catches the NY Fed ON RRP dollar-versus-billion trap and future rebasing mistakes without firing on arithmetic.

**HTTP client policy for flaky hosts.** Use httpx default headers. One retry helper in the fetch layer: 403, 429, and 5xx are retryable with backoff; `QuotaExceeded` is never retried. Record the attempt count beside `http_status` in the snapshot row. A transient 403 from a government host is a normal condition, not an edge case. Series identity is the provider code plus the native series code; no separate id-mapping column unless a provider renames codes.

### 4.3 Rules for the data layer

1. Raw is never overwritten. Curated tables must be rebuildable from raw files plus code version.
2. A failed fetch records `status = failed` and keeps the last good data. Downstream nodes are marked stale and the interface shows stale. Nothing is silently dropped.
3. A series with `vintage_mode = snapshot_only` renders "latest vintage only". It may appear in the current state read with that label. It cannot be used for historical theses or backtests.
4. An empty revision diff on a snapshot-only series means "revisions not observable", never "never revised".
5. A state label is valid only when label equals rule applied to evidence, and both rule and evidence ship with the record.
6. Never recompute a state in place after changing a threshold. Publish a new rule version and a new record.
7. Every derived value stores its formula and input hashes. Estimated values store method and uncertainty. Nothing derived is labelled observed.
8. A splice across a definition change fails a test unless a break flag is recorded on the series.
9. An ephemeral source never writes a file under `data/raw/` or a row in `snapshot` or `observation`. A test asserts this.
10. No stored URL, log line, error message, or test fixture contains `api_key=` with a real value. Redaction happens in the store layer and a test scans outputs for the pattern.
11. A fetch response is accepted only if content type and body match the parser (for example JSON, not an HTML error page with status 200). A missing value is stored with its status and footnote, never as zero.
12. When a route fails or its quota is spent, the exporter uses the next route in `series_route` priority order and records the route in the footer. A mirror never silently outranks the system of record.
13. A newly appended value that fails its series check (`ratio` band with a near-zero difference fallback, or `sigma` against 8 times the median absolute deviation of recent changes with a bounded fallback) fails the run unless the series has a reviewed `allow_level_shift` entry, which writes an `ingest_overrides` row keyed by stage, series, and date. The same validator runs at the ingest and derive gates. This is a unit and rebase guard, not a judgment about the data.
14. A non-redistributable or `convenience_readonly` series never exports a level or a raw change. Its board tile shows derived state only, and its frozen evidence contains derived quantities only. A guard test scans the export for violations.
15. A rule, model, or edge test is not run against data until a `rule_trial` row exists for it. Thresholds and evaluation windows are frozen in the rule version before the first test. Changing a threshold creates a new version and a new trial row.
16. An evaluation whose outcome window is h months purges training labels that overlap the test window and embargoes at least h months after it. Walk-forward with vintage data is the default replay. CPCV waits for Stage 6.
17. A `causal` edge requires a claim card. Without one, the edge is an `association` or a `hypothesis`. Same-period edges are acyclic; feedback edges carry a lag. An edge whose cause is published after the effect's decision time is invalid for real-time use.
18. A state record is real-time only: `record_kind` is `rule` or `filtered`, and `data_cutoff <= as_of`. Smoothed probabilities are research output and never enter `states.json` or `board.json`.
19. Every forecast carries 80% and 95% intervals. A complex model is kept only if it beats the four simple benchmarks on rolling-origin evaluation at 3, 6, and 12 months. Residual diagnostics gate any model.
20. For a state record, the label computed on the first-release vintage is compared with the label on the latest vintage. If they differ, the record is marked `revision_sensitive` and both labels are shown.
21. An edge is promoted only by passing the ladder tests in docs/10 section 8.3: a trial row for association; a claim card plus design tests and falsification checks for causal. `promoted_at` and `promotion_ref` are set. A failed check demotes the edge one rung and records `demotion_note`; the trial row is kept.
22. A state rule, percentile, or z-score does not pool across a structural break listed in `series.breaks` without a split and a trial row. A rule scored on fewer than 24 monthly observations after its latest break is labelled `provisional` and records `post_break_months`.
23. Every state record carries `ragged_edge`: the last observed period for each input at `as_of`. A release record carries first value, prior expectation, and surprise.
24. A credit impulse is computed as the change in the 12-month flow of credit divided by GDP and stored with its formula. A derived credit impulse not scaled by GDP fails validation.
25. A forward curve, forward rate, or FX forward is labelled break-even, never expected path. A valuation read uses a risk-free rate in the same currency as the cash flows and does not add a country risk premium on top of a yield that already contains default risk.

### 4.4 Lineage

The declared pipeline DAG lives in `config/pipeline.toml`: node key, kind (`source`, `snapshot`, `dataset`, `transform`, `state`, `export`), and upstream keys. Observed runs live in the `run` table. Staleness is computed by walking the declared graph in Python and propagating downstream only when an upstream output hash changes. The vocabulary borrows from OpenLineage (dataset, job, run, version) without its event transport or collector, which is overkill at this scale.

### 4.5 Causal graph

Series double as causal nodes, plus a small set of concept and selection nodes. Every edge is typed: identity, causal, association, or hypothesis. Identity edges are accounting constraints with null confidence; the residual is computed from data and shown. Causal edges require a claim card in `config/graph/claims/` (treatment, contrast, time zero, design, adjustment set, positivity check, selection note). Association edges carry estimation window, stability check, and a trial row. Hypothesis edges carry an author and rationale and render dashed. An untyped edge fails validation. Edges climb the ladder only by passing the promotion tests in docs/10 section 8.3, and can be demoted. Same-period edges form a DAG; feedback loops are lagged edges in a time-unrolled graph. No graph database; two tables are enough. Full rules in docs/09 section 2 and docs/10 section 8.3.

Config directories for the domain layer: `config/breaks/` (one file per structural break: id, date, source, affected series, split rule) and `config/scenarios.toml` (named tail scenarios with trigger and transmission channel). Both are config, not tables; the table count stays at thirteen.

### 4.6 Export contract

The exporter writes deterministic, sorted JSON into `web/public/data/`:

| File | Contents |
|---|---|
| `manifest.json` | Build time, code version, data cutoff, country list, warnings, rule versions, file index. |
| `series/<series_id>.json` | Series metadata, provenance block, latest observations, revision summary. Only series with `redistributable = true` include levels; others include derived state only. |
| `board.json` | M0 tiles for the country: state label, headline value where allowed, change where allowed, percentile, distribution summary, stale or missing flag, channel, rule ref. For non-redistributable or `convenience_readonly` series, headline value and change are omitted and only the derived percentile and label appear. Also carries the top-five layer from `config/board/US.yaml` with its hash. |
| `states.json` | Current and recent state records with frozen evidence. Evidence for rules that touch `convenience_readonly` series stores derived quantities only, never raw levels or raw changes. |
| `graph.json` | Nodes and typed edges for the transmission map. |
| `rules.json` | Full text of every rule version referenced by any state record. |
| `lineage.json` | Nodes, last run status, upstream and downstream links, stale flags. |

Rules: sorted keys, sorted rows, no NaN (use `null` with a status), and a schema check in tests. Old rule versions are shipped because the static site has no backend to look them up.

---

## 5. Frontend

### 5.1 Views for Stage 1

1. **M0 board (`#/us`)**: five tiles only: Growth and slack, Inflation, Policy and liquidity, External, Market pricing. A top-five "what matters now" block sits above the tiles, each item with a written reason and expiry. Each tile is a compressed chart: state label, value, change, a small distribution or percentile strip, as-of date, and stale or missing badge. Not a pill.
2. **Cockpit (`#/us/cockpit/<tile>`)**: every series behind the tile, with its chart, distribution, contributions, history, and provenance.
3. **Variable page (`#/us/var/<series_id>`)**: definition, transformation, chart, revisions, rule link, source, licence, breaks, and raw snapshot hash.
4. **Transmission map (`#/us/map`)**: typed causal graph for the country. Identity edges solid, causal edges solid and weighted by evidence, association edges dotted, hypothesis edges dashed. Click an edge to see mechanism, claim card, trial row, and evidence.
5. **Changelog and calendar (`#/us/changelog`)**: what changed this refresh, revisions, upcoming releases. Stage 2 if time is short.

### 5.2 Components

One shared component per chart type and per provenance element. A chart cannot ship without the shared `ProvenanceFooter`, which prints source, series ID, as-of date, vintage, transform, and status. A state tile cannot ship without the shared `RulePanel` link. Missing and stale badges are shared. No chart component accepts a second y-axis. Bars start at zero by construction. Linked brushing is held in Svelte state and re-renders the plot; if it becomes central, ECharts is the fallback.

### 5.2a Tooltip and glossary components (docs/03 section 4.2, D39)

- `TooltipCard` is the one tooltip component for every chart. It shows the value line first, then the plain line and the how-to-read line from `config/glossary.yaml`, with the technical line and provenance record behind one expander.
- `GlossaryTerm` wraps any technical word in a tooltip, axis label, or state label and looks up its entry by id. A term without an entry fails the build test.
- `GlossaryPage` renders the same file grouped by layer as the learning surface of the desk.
- The glossary is a build-time input: it is loaded, validated, and bundled, so tooltips never fetch it at pointer time.

### 5.3 Local preview and routing

The site uses hash routes (`#/us/...`), so deep links work on GitHub Pages without server rewrites. Set the Vite `base` to the GitHub project subpath (for example `/macro-desk/`) unless the site is published at the user-site root. `desk serve` serves the built site on 127.0.0.1:8765. Opening `index.html` directly from disk will not work because browsers block `fetch()` from `file://`; the preview command is the offline path.

---

## 6. Repository layout

```
macro-desk/
  README.md
  NOTICE.md
  pyproject.toml
  uv.lock
  .env.example
  .gitignore
  .gitattributes
  config/
    sources.toml
    pipeline.toml
    series/US.toml
    rules/US/*.yaml
    graph/US.yaml
    board/US.yaml
  src/macrodesk/
    cli.py
    doctor.py
    fetch/
    store/
    derive/
    state/
    graph/
    export/
    serve.py
  data/                  (gitignored)
    raw/
    desk.db
    export/
  web/
    package.json
    package-lock.json
    vite.config.js
    src/
    public/data/         (exported JSON, committed)
    dist/                (built site, gitignored)
  tests/
    fixtures/
  docs/
  research/
  .github/workflows/pages.yml
```

`data/` is gitignored in full. `web/public/data/` holds only the export allowed by the `redistributable` flag. `web/dist/` is rebuilt in CI. The repo path on Windows should stay short (for example `C:\desk` or the current `Macro_Desk` folder); long paths should be enabled in Windows.

---

## 7. Data sources, licensing, and the first 19 US series

### 7.1 The FRED tension and the split rule

FRED's terms of use forbid storing, caching, or archiving FRED content in any database or archive, and forbid use in AI or ML training. ALFRED, the vintage archive, is only reachable through FRED. At the same time, the Federal Reserve Board is retiring its own bulk download program and pointing users to FRED. This tension is the main licensing constraint on the desk.

Rule adopted (D21):

- **Primary agencies are the system of record**: BLS, BEA, US Treasury, DOL, Federal Reserve release files, NY Fed, EIA, World Bank. Their terms permit local use and, for most, redistribution with attribution.
- **FRED and ALFRED are discovery and live vintage replay only.** The desk does not archive FRED payloads. Where a true vintage is needed for research, ALFRED is queried live and the result is shown with attribution, not written into the persistent database.
- **Publish derived state, not raw licensed levels.** The `redistributable` flag defaults to deny. The exporter drops levels for denied series and publishes only derived metrics (percentile rank, z-score, contribution, state label) with attribution.
- **Concrete legal files.** `NOTICE.md` quotes the FRED terms, the required string "This product uses the FRED API but is not endorsed or certified by the Federal Reserve Bank of St. Louis." appears in every chart footer and the site footer whenever FRED-derived values are shown, no FRED logo is used, no hostname contains "FRED", and the project states that data is not used for AI or ML training.
- **Residual licence risk, stated honestly.** FRED's terms contain no carve-out for derived values: the prohibitions cover derivative works and storing any portion of FRED content. The practical close is that 14 of the 15 US series have a verified primary-agency route, including the 10y breakeven derived from two Treasury files. Only the national seasonally adjusted initial claims headline lacks a clean keyless machine route: the DOL publishes it as a weekly PDF, the HTML page is JS-instrumented, and the state-level CSV is not seasonally adjusted. For v0 the route is FRED ICSA as `convenience_readonly`: ephemeral, never stored, and only derived state (percentile rank of the 4-week change) is published, never the weekly level or the raw change. That reduces the exposure but does not retire it, because a percentile computed from FRED content is still a derivative. The residual risk is unquantifiable, affects one series out of fifteen, and the mitigation is named: derived-only publication, the route named in the provenance footer, no levels. A DOL PDF parser can replace the FRED route later; it is a parsing cost, not an access problem, and would need its own adapter, fixture, and row-count test. Before the PDF, check the DOL newsroom release text pages, which may carry the same national numbers as plain text (unverified). Version 0 ships with zero FRED levels in the public repo. FRED stays a research convenience, not a data dependency. We do not rely on a favourable reading of the terms; we avoid the dependency where we can and disclose the one place we cannot.
- **DBnomics licence gate.** DBnomics keeps past revisions but exposes no general per-series vintage query, so it is not an ALFRED substitute. Its data carries the original provider's licence, and the API is for focused queries, not bulk mirroring. Each provider record exposes a `terms_of_use` URL; the adapter reads it and the series registry records the licence. It is a `persist` source only when the provider terms allow it.
- **Fed Data Download Program retirement.** Preformatted packages disappear on 31 March 2027 and the page on 1 July 2027. The series registry uses agency release files that survive that date and never hardcodes the retiring download page.

### 7.2 First 19 US series (v0 module)

Five board tiles map to the US framework in `docs/02_state_variable_framework.md`. Prefix map: S1 growth, S2 slack (folded into the Growth and slack tile), S3 inflation, S4 policy and liquidity, S5 external, S6 market pricing.

| # | Desk ID | Measure | Primary source | Access | Policy | Public export | Channel | Board tile | Vintage |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `US.S1.GDP_REAL` | Real GDP, q/q annualized | BEA NIPA (Table 1.1.6, API) | free key | persist | level + derived | earnings | Growth and slack | snapshot from first run |
| 2 | `US.S1.PAYROLLS` | Nonfarm payrolls, m/m change | BLS CES `CES0000000001` | key optional | persist | level + derived | earnings | Growth and slack | snapshot from first run; ALFRED live replay |
| 3 | `US.S1.UNRATE` | Unemployment rate | BLS CPS `LNS14000000` | key optional | persist | level + derived | earnings | Growth and slack | snapshot from first run; ALFRED live replay |
| 4 | `US.S2.CLAIMS` | Initial claims, weekly, national SA | FRED ICSA `convenience_readonly`; DOL weekly PDF optional later | free key | ephemeral | derived only | earnings | Growth and slack | live only; never stored |
| 5 | `US.S3.CPI_CORE` | Core CPI, y/y and 3m annualized | BLS CPI `CUSR0000SA0L1E` | key optional | persist | level + derived | discount_rate | Inflation | snapshot from first run; ALFRED live replay |
| 6 | `US.S3.PCE_CORE` | Core PCE, y/y and 3m annualized | BEA PCE | free key | persist | level + derived | discount_rate | Inflation | snapshot from first run; ALFRED live replay |
| 7 | `US.S4.EFFR` | Effective fed funds rate | NY Fed markets API | keyless | persist | derived only (terms to confirm) | discount_rate | Policy and liquidity | snapshot from first run |
| 8 | `US.S4.FED_ASSETS` | Fed total assets (H.4.1 total assets line) | Fed H.4.1 XML zip | keyless | persist | level + derived | risk_appetite | Policy and liquidity | snapshot from first run (weekly) |
| 9 | `US.S4.ON_RRP` | Overnight reverse repo | NY Fed markets API | keyless | persist | derived only (terms to confirm) | risk_appetite | Policy and liquidity | snapshot from first run |
| 10 | `US.S4.TGA` | Treasury General Account | Treasury Fiscal Data DTS | keyless | persist | level + derived | risk_appetite | Policy and liquidity | snapshot from first run (restated intra-month) |
| 11 | `US.S5.DOLLAR_BROAD` | Broad nominal dollar index | Fed H.10 | keyless | persist | level + derived | context | External | snapshot from first run |
| 12 | `US.S6.UST_10Y` | 10y nominal yield | Treasury daily yield curve CSV | keyless | persist | level + derived | discount_rate | Market pricing | snapshot from first run |
| 13 | `US.S6.UST_10Y_REAL` | 10y real yield | Treasury real yield curve CSV | keyless | persist | level + derived | discount_rate | Market pricing | snapshot from first run |
| 14 | `US.S6.BREAKEVEN_10Y` | 10y breakeven (series 14) | Derived: series 12 minus series 13 | derived | n/a | level + derived | discount_rate | Market pricing | derived |
| 15 | `US.S6.TERM_PREM_10Y` | 10y term premium (ACM) | NY Fed ACM legacy XLS (xlrd) | keyless | persist | derived only (terms to confirm) | discount_rate | Market pricing | snapshot from first run |
| 16 | `US.S6.UST_3M` | 3m bill yield (D41) | Treasury daily yield curve CSV | keyless | persist | level + derived | discount_rate | Market pricing | snapshot from first run |
| 17 | `US.S6.UST_2Y` | 2y nominal yield (D41) | Treasury daily yield curve CSV | keyless | persist | level + derived | discount_rate | Market pricing | snapshot from first run |
| 18 | `US.S6.UST_5Y` | 5y nominal yield (D41) | Treasury daily yield curve CSV | keyless | persist | level + derived | discount_rate | Market pricing | snapshot from first run |
| 19 | `US.S6.UST_30Y` | 30y nominal yield (D41) | Treasury daily yield curve CSV | keyless | persist | level + derived | discount_rate | Market pricing | snapshot from first run |

Public export note: 15 of the 19 series show levels (the 14 government-published series plus the breakeven derived from Treasury files). Four series show derived state only in v0: claims, EFFR, ON RRP, and term premium. The last three are conservative pending a check of NY Fed redistribution terms; raising the flag later changes one config value, not the architecture. Claims stays derived-only in v0.

Derived in the same stage (two measures, not three): net liquidity = Fed assets minus ON RRP minus TGA (`risk_appetite`); real policy gap = EFFR minus core PCE y/y (`discount_rate`). The 10y breakeven is series 14, not an extra derived measure. Next when needed: industrial production, job openings, headline CPI, federal debt.

Vintage note: the desk's own vintage history starts on the first refresh. In addition, the Philadelphia Fed Real-Time Data Set (RTDSM) can backfill US vintages for covered series (about five of the 19: real GDP, payrolls, unemployment, core CPI, core PCE), with quarterly vintages from November 1965 and monthly vintages for some series such as CPI. RTDSM terms of use and exact series definitions are verified before Stage 1 stores files. For uncovered series, the interface can show the current published series with release dates, but not what was known at an earlier date. ALFRED live replay remains an online-only research view and is never stored. Details and the mapping table are in docs/09 section 6.

Verified access notes as of 22 December 2026:

- Treasury Fiscal Data and yield curve CSV files are keyless and unrestricted. Auction rows include announced but unaudited items with null fields; filter them out.
- BLS API v2 works without a key at 25 queries per day, 25 series per query, 10 years per query; a free key raises this to 500 queries per day, 50 series, 20 years. Real data holes exist (for example the October 2025 CPI lapse), so missing values must be shown, not zero-filled.
- BEA needs a free key. The rate limit is not published; assume modest use with backoff.
- NY Fed markets API and ACM file are keyless. EFFR uses `/api/rates/unsecured/effr/last/3.json` (or `/search.json?startDate=&endDate=`), which returns the effective rate, percentiles, volume, revision indicator, and the target band. SOFR uses `/api/rates/secured/sofr/last/5.json`. ON RRP uses `/api/rp/reverserepo/all/results/lastTwoWeeks.json` or `/api/rp/reverserepo/propositions/search.json?startDate=...&endDate=...`. RRP amounts come back in dollars, not billions, while the FRED series is in billions; convert explicitly and test the unit. `/api/rates/all/latest.json` returns every published rate in one call. Chicago Fed NFCI API paths were not reachable; use the Excel file or FRED only for discovery.
- DOL claims: the ETA 539 CSV is keyless but state-level and not seasonally adjusted. The national seasonally adjusted headline is published only in the weekly PDF release (`https://www.dol.gov/ui/data.pdf`, 200, application/pdf) and on a JS-instrumented HTML page that carries no static table. No national CSV was found. For v0 the claims series uses FRED ICSA as `convenience_readonly`; a PDF parser is optional later. Earlier 403 responses were transient, so treat 403 as retryable with backoff.
- Fed H.4.1 and H.10 publish XML/CSV release files. SEP and SLOOS are PDF/HTML only, so they are out of v0.
- EIA v2 needs a free key, 5,000 rows per response, paginate.
- DBnomics is keyless but no longer carries FRED as a provider; it mirrors BEA, BLS, FED, EIA, IMF, WB, OECD, BIS, SAFE, and China NBS. It keeps revisions but has no general per-series vintage query, and it is meant for focused queries with a per-provider licence check.
- Philadelphia Fed Real-Time Data Set (RTDSM): live page confirmed on 22 December 2026 with a complete vintage history download, monthly updates, and quarterly plus some monthly vintages (CPI). Terms of use and exact series definitions (payrolls in particular) are not yet verified. See docs/09 section 6.
- World Bank Pink Sheet monthly XLSX is keyless and is the reliable free source for cocoa and oil monthly averages. ICCO and ICE publish PDF/XLSX or licensed settlement data; no free API found.
- China: NBS via DBnomics or direct JSON (Chinese-first, unreliable from outside China); PBOC HTML/PDF only; SAFE via DBnomics. Nigeria: CBN, NBS, DMO publish Excel/PDF; NGX and FMDQ have no free machine API and some data is gated. Expect scrape-and-transcribe for Nigeria, to be verified in its own round.
- CoinGecko demo plan limits need a check at signup; DefiLlama free endpoints work today but some are being retired, so the crypto adapter needs a provider abstraction later.

What was not verified: FRED's numeric rate limit (none published; design for about 120 requests per minute with backoff), BEA's numeric rate limit, CFTC keyless access (403 from this network), and all China and Nigeria sources live.

---

## 8. Build stages and gates

| Stage | Scope | Gate to pass before the next stage |
|---|---|---|
| 0. Problem definition | Scope, state framework, visual spec, graph notes, review resolutions, stack (this document). | Owner approves the stack and the review resolutions. |
| 1. US skeleton | Repo scaffold; 19 series; bitemporal SQLite; raw snapshots; persistence policy enforced in the store; redaction and fetch budget; NOTICE.md; provenance footer; five board tiles with starter rules; top-five layer; M0 board plus one full cockpit (Inflation); missing and stale states; `rule_trial` log; claim cards for the US graph edges; RTDSM backfill where terms and coverage are verified; naive benchmark bands on tile key series; tests; local serve; Pages deploy. | Usable gate: every board tile has a live series with full provenance; missing and stale render; one historical episode is explained using only data available at the time, from RTDSM vintages, ALFRED live replay, or agency release dates, with each value labelled latest-vintage-only where applicable; every state record has `data_cutoff <= as_of`; every rule test has a trial row; every causal edge has a claim card; the owner can explain the US state in sixty seconds; every state label opens its rule and evidence; tests pass offline. |
| 2. China module | NBS, PBOC, SAFE series; five tiles; same data contract; credibility and cross-check notes. | Same usable gate, plus at least one cross-check proxy per contested series. |
| 3. Nigeria module | CBN, NBS, DMO, NGX, FMDQ; FX official, parallel, and spread; non-oil GDP emphasis; fiscal channel; NGX coverage. | Same usable gate, plus parallel FX method documented and oil not the lens. |
| 4. Commodities | Oil and cocoa as separate modules; World Bank Pink Sheet first, then EIA and ICCO/ICE as access allows; typed links into Nigeria. | Both modules live; cocoa weight caution visible; links typed and evidenced. |
| 5. Assets | US and NGX equities; crypto registry and fundamental layer; Asset Lens fields. | Asset Lens fields present; crypto three questions answered per coin; float and unlocks shown. |
| 6. Theses and models | Thesis card, path-dependent scenarios, backtests. | Not now. |

Round 4 before Stage 1: lock the US state rules and thresholds, the five tile definitions, and the top-five format for owner sign-off. Add the five method items in docs/09 section 8: state kind per tile, revision class and vintage source per series, freeze list, first claim cards, benchmark set and evaluation window. Add the three domain items in docs/10 section 10: edge rungs and promotion test, release ledger format, scenario register. Then Stage 1 build starts.

---

## 9. Hardware budget and operations

| Item | Budget |
|---|---|
| Pipeline memory | Under 300 MB. SQLite and `httpx` only. No local model. |
| Frontend memory | Browser tab about 200 to 400 MB. Static assets under 1 MB gzipped plus JSON. |
| Refresh time | Under 60 seconds for 19 series on a normal connection. Export under 2 seconds. Site build under 15 seconds. |
| Disk | Raw snapshots under 100 MB per year. Database under 50 MB. Repo under 10 MB without raw data. |
| Tests | Pipeline suite under 30 seconds offline. Three Playwright smoke tests. |

Windows specifics: keep the repo path short; enable long paths; set `PYTHONUTF8=1` for the CLI; `.gitattributes` with `* text=auto eol=lf`; commit both lockfiles; use `npm ci`, never `npm install`, to avoid missing native optional dependencies; `desk doctor` checks Python, Node, SQLite, disk space, and network before any refresh.

Secrets: `.env` local and gitignored, `.env.example` committed with empty values. Keys are redacted from stored URLs and snapshot metadata. GitHub Actions has no API keys because it only builds and deploys committed artifacts. The refresh runs on the owner's machine.

---

## 10. Risks and mitigations

| Risk | Mitigation |
|---|---|
| FRED terms conflict with archiving | Primary agencies are the system of record. FRED and ALFRED are discovery and live replay only. Store-layer policy blocks any FRED persistence. Exporter is deny-by-default on redistribution. NOTICE.md, required notice, no logo, no FRED hostname, no AI training. Residual question on derived statistics recorded as unverified. |
| Two toolchains drift (Python and Node) | Commit `uv.lock` and `package-lock.json`. `desk refresh` never touches Node. `desk doctor` reports both versions. Pin major versions. |
| Windows native build friction | Short path, long paths enabled, UTF-8 mode, LF line endings, `npm ci` only, and a `doctor` command that fails early with a plain message. |
| Provenance becomes decoration | Tests enforce: every observation has source, snapshot, published_at, retrieved_at; every state has rule and evidence; every chart gets the shared footer; a splice without a break flag fails. |
| Complexity creates false confidence | Board capped at five tiles. Top-five layer with written reasons and expiry. Channel tags on every variable. Context panels labelled. |
| Scope creep | Fixed sequence US -> China -> Nigeria. Usable gate per module. No fourth country, no third commodity. Stop rule deferred but stage gates pause progress. |
| AI-maintained code drifts | Small modules, typed configs, one CLI, recorded fixtures, deterministic export, docs updated with each rule version. |

---

## 11. Decisions added this round

| ID | Decision | Answer |
|---|---|---|
| D20 | Stack | Python 3.14 with uv; SQLite as the single system of record; raw gzip snapshots content-addressed; httpx; own `desk` CLI with TOML DAG; Vite + Svelte 5 + Observable Plot static site; pytest with recorded fixtures and Playwright smoke tests; GitHub Pages via Actions. |
| D21 | Data licensing | Primary agencies are the system of record. FRED and ALFRED are discovery and live vintage replay only and are never archived. `redistributable` flag defaults to deny; public export carries derived state with attribution. |
| D22 | First US slice | 15 series across five board tiles (the 10y breakeven is series 14), plus two derived measures: net liquidity and real policy gap. Details in section 7.2. |
| D23 | Method foundations | Six method sources adopted on 22 December 2026: What If; Hamilton; Kim and Nelson; Hyndman and Athanasopoulos; Lopez de Prado; Croushore and Stark. Build rules in docs/09. |
| D24 | Causal edge standard | Edge types: identity, causal, association, hypothesis. Causal edges require claim cards. Causal graphs are acyclic in time; feedback is lagged. |
| D25 | State kinds | Rules are deterministic; latent regimes report filtered probabilities. Smoothed probabilities are hindsight and never state records. One latent pilot on US growth as a research view. |
| D26 | Forecast baseline | Four benchmarks first; complex models must beat them on rolling-origin evaluation at 3, 6, 12 months; 80% and 95% intervals on every forecast; residual checks gate models. |
| D27 | Trial log | New `rule_trial` table. Every test logged before the result is seen. Thresholds frozen. Overlapping outcomes purged and embargoed. Walk-forward with vintage data is the default. |
| D28 | US vintage backfill | RTDSM backfill for covered US series; vintage-first replay is the default; revision sensitivity shown. China and Nigeria keep own vintages from day one. |
| D29 | Domain sources | Second batch adopted: 19 PDFs and 3 official URLs. Reading map and rules in docs/10. Scope, sequence, and stack unchanged. |
| D30 | Evidence ladder | hypothesis to association to causal, with written promotion tests and demotion. Failed tests stay in the trial log. |
| D31 | Nigeria structural breaks | Break register; post-break scoring only; 24-month minimum before a state is scored, otherwise provisional. |
| D32 | Credit is a flow | Credit impulse defined exactly; TSF composition shown; saving minus investment; credit impulse edge is association at best. |
| D33 | Break-even is not a forecast | Forward curves and forwards are break-even; UIP and the expectations hypothesis are hypotheses. |
| D34 | Oil is three shocks | Shock mix reading; oil edges split by shock type; cocoa uses storage logic and the ICCO quarterly source. |
| D35 | Currency-consistent valuation | Same-currency risk-free rate; no double-counted country risk; normalised earnings; peer-group multiples; crypto valuation as scenario. |
| D36 | Stablecoins | Separate crypto class; Nigeria FX context series; named tail scenarios; no state input in Stage 1. |
| D37 | Release ledger | Ragged edge on every state record; release ledger fields; no nowcasting model in v0. |
| D38 | Market pricing tile | No carry or earnings-yield read in Stage 1. The US Market pricing tile keeps its 15 series and two derived measures. |
| D39 | Tooltip stack | Observable Plot SVG plus a Svelte tooltip layer (HTML tooltips, crosshair, pinning, linked highlighting). Every tooltip carries a plain line and a how-to-read line from `config/glossary.yaml`, with the technical definition on demand (docs/03 section 4.2). No three.js in v0. One lazy-loaded three.js view allowed later for a genuinely 3D visual. Confirmed by the owner, 23 December 2026. |
| D40 | Nigeria and licence defaults | 24-month provisional threshold stands as a design choice. Peer-to-peer naira premium not collected in v0. ICCO Bulletin citation-only until terms are known. CBN history from the statistics database. Confirmed by the owner, 23 December 2026. |
| D41 | Full curve set on the US Market pricing tile | Add 3m, 2y, 5y, and 30y nominal Treasury yields (four new series, 15 to 19) so the ten curve pairs and the four regimes can be computed from own data. Accepted by the owner, 23 December 2026. |

---

## 12. Open items

1. Round 4: US state rules, thresholds, and label mapping for the five tiles; top-five format; first cockpit choice (proposed: Inflation); plus the five method items in docs/09 section 8 and the three domain items in docs/10 section 10.
2. Repo name and public URL on GitHub.
3. Whether to add a code licence (for example MIT) and a docs licence for public release.
4. Crypto registry and cocoa source remain open for their stages.
5. Stop rule remains deferred by the owner.
6. RTDSM terms of use, download format, and exact series definitions (payrolls in particular). Check before Stage 1 stores files.
7. Whether the latent growth regime pilot runs in Stage 1 research or waits for Stage 2.
8. Domain sources: both 23 December PDFs were read and absorbed (NBS rebasing, docs/10 section 4; Giannone, Reichlin and Small, docs/10 section 8.1). Image-only sources are deferred until OCR (docs/10 section 11). ICCO is citation-only and the peer-to-peer naira premium is not collected (D40, proposed).
9. Closed 23 December 2026: no carry or earnings-yield read joins the US Market pricing tile in Stage 1 (D38, owner accepted). Global Flows links opened and adopted: rates layer, six rates rules, glossary (docs/11). Tooltip explanations added (docs/03 section 4.2).
10. Closed 23 December 2026: D39, D40, and D41 confirmed by the owner (proceed). The US series count is 19. Round 4 rules and thresholds are drafted in docs/12 and signed off by the owner on 23 December 2026. Stage 1 (US skeleton) built and the usable gate met locally on 23 December 2026; see docs/07.
