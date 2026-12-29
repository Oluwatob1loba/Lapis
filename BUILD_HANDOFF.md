# Lapis build handoff

Date: 29 December 2026. This file records where the build is and how the next step is taken. The build plan is in `docs/08_stack_and_build_plan.md`.

## Done

- **Steps 1 to 8**: pipeline, store, adapters, state rules, release ledger, export, the object template from config, and the desk shell with 40 routes and five redirects. Tests cover rules, curve classifier, store, freeze check, pages and first load.
- **Step 8b**: one shared library of 123 boxes and 186 links, 27 maps, side card, push mechanics (arrows only, no numbers) and phone layout.
- **Step 12**: Philadelphia Fed RTDSM change-only vintages, vintage-first replay for past labels, revision summary on question 6 (`revisions.json`, labels and counts only), 12 golden values in `tests/golden/us_2026-12.json`, and DOL national initial claims history.
- **Step 9**: US inflation page, frozen rule `US.V2.INFLATION`, eight lines, gaps named, under 700 visible words.
- **Steps 9 and 10 data and rules**: 21 series added (93 in the registry), `US.V1.GROWTH`, `US.V4.EXTERNAL` and `US.V5.BALANCE_SHEET` frozen; identities pass; benchmarks recorded. `US.V3.POLICY` dropped as written. Page layouts for policy, growth, balance sheet, external and equity backdrop are held until the UI/UX spec is applied.
- **Step 8c**: tab frame on every live object page, with the chosen tab in the address; shared Rules, Links and Data engines; What-if lab, Curve through ten years and Split on the rates page; Time and revisions on inflation. Engine figures load only when a tab needs them.
- **Step 8d**: palette, type and phone rules on the board, homes, links page and reference pages; Archivo bundled; board cell fills the side card; homes use the map component; `#/links` is the whole-desk map plus every link; `docs/ADD_A_PAGE.md` added.

## Next

- The five remaining US object page layouts: policy, growth, balance sheet, external, equity backdrop. Their data and rules are done.
- China, then Nigeria, commodities, BTC and ETH, through the same object template driven by config.
- Move the older BLS JSON-adapter series to flat files before the next full fetch.
- Fed H.4.1, H.10, DOL claims and TIC primary routes stay in parallel until seven clean days agree (2 so far); `redistributable` stays false.

## Standing rules for every step

1. One step at a time. Each ends at its checkpoint: all tests pass, the build runs, one line in `docs/07_r_and_d_backlog.md`, a commit.
2. Copy the database before any migration.
3. Frozen rule hashes never change. The freeze test runs at every checkpoint.
4. A route that fails becomes a gap row with its reason. Never a proxy, never a number from memory.
5. A failed test stops the step. Do not move a threshold to pass it.
6. No source outside the documented source list without adding a row: address, terms, date read.
7. A new threshold is computed by script from stored data, then written, registered and used.
8. Push at steps marked ship, or when the maintainer asks.
