# Lapis build handoff

Date: 27 December 2026. This file records where the build is and what the next step is. The source of truth for steps 5 to 24 is `LAPIS_WHOLE_PRODUCT_RETURN/08_BUILD_PLAN.md` (inside `LAPIS_WHOLE_PRODUCT_RETURN.zip`).

## Done

- Steps 1 to 5 of the whole-product plan. Step 5 repaired the trial ledger, backup retention, auction type groups, the closed-series state, expected release dates and board copy.
- Step 5 checkpoint: two builds in a row add no trial row; a backup restore test passed before pruning; 55 tests pass; six frozen hashes unchanged; board and rate page clean at 1280 and 420 px; steps 4 and 5 pushed (`18e75ec`).
- Step 6: route test from the laptop. 70 addresses opened once, 51 works, 19 blocked, 0 changed; 62 samples in `research/samples/`; full ledger, terms sentences, U-to-R resolutions and OPEN answers or defaults in `research/route_test_v1.md`. No adapter written. Step 6 is local only, not pushed.

- Step 7: object template from config. `config/objects/US.OBJ.RATES.toml` and `desk/objects.py` write `site/public/data/objects/US.OBJ.RATES.json` from `desk/export.py`; shared blocks in `site/src/components/object/` and one `ObjectPage.svelte` draw them in order; `RatesComplex.svelte` removed. Step 7 checkpoint: 588 visible words at 1280 by 800 (under 700), 8 of 8 lines above the fold at 1280 and 6 of 8 at 420 by 900, all observed values and the benchmark unchanged, 63 Python tests plus 4 Playwright tests pass, six frozen hashes unchanged. Step 7 is marked ship.

- Step 8: desk shell, all 40 routes. `site/src/lib/routes.js` (40 routes, five redirects), per-route loaders in `site/src/lib/data.js`, shell in `site/src/App.svelte` (header, Reference menu, search, path line, help strip, footer, pins), state table in `Board.svelte`, one home in `PlaceHome.svelte`, `NotBuilt.svelte` for the 26 unbuilt objects, short first versions of the eight reference pages and `SeriesPanel.svelte`. Data: 27 `config/objects/*.toml` (one live, 26 stubs), `objects/index.json`, `objects/live.json`, split `US.OBJ.RATES.detail.json`, new `board.json` shape, six rules in `rules.json`, `sources.json` and 14-file `manifest.json`. Step 8 checkpoint: 71 Python tests pass (TEST-PAGE-COUNT, TEST-BOARD-MATRIX, TEST-STATES, TEST-PLAYWRIGHT on all routes, first load under 300 KB), zero console errors and no horizontal scroll at 1280 and 420 px, board 250 words (350 budget), homes at most 283 (400 budget), six frozen hashes unchanged. Step 8 is marked ship; steps 6, 7 and 8 push together fast-forward.

- Step 9, first page: US inflation. `config/objects/US.OBJ.INFLATION.toml`, frozen rule `US.V2.INFLATION` (`84aafb35...`, trial RT-US-009), eight lines, 8 dimensions, 13 of 16 legs present, 3 named gaps, the October 2025 gap sentence, composition as a note, 4 links (1 identity, 2 hypotheses, 1 association). `InflationCockpit.svelte` removed. `tests/test_step9.py` adds TEST-US-VECTOR-FREEZE, TEST-US-IDENTITIES, TEST-US-GAP-MONTH, page suite, neutral colour and first load. Commit `38ed621`, local.

- Steps 9 and 10 data and rules under C-21 (27 December 2026): 21 series added (93 in the export): EFFR target range low and high from the same NY Fed answer, SOFR, GDP contributions (BEA T10102), real GDI (T11701), real income less transfers (T20600), real consumption (T20803), weekly hours (CES0500000002), JOLTS openings rate, productivity (PRS85006091), trade exports and imports, current account, receipts and payments (T40100), nominal GDP (T10105), corporate profits (T11200), H.4.1 total liabilities and capital (RESPPL_N.WW). `desk/adapters.py`: `fetch_effr_many`, `fetch_sofr`, quarterly periods in BLS flat files, H.4.1 spec for total liabilities and capital. `desk/migrate.py`: documented lag days used as assumed publication dates for weekly and monthly series with no calendar rule (H.4.1 +1 day, H.10 +3, TIC +45, DOL +5). Rules frozen: `US.V1.GROWTH` (`252f3df9...`, 14 inputs, RT-US-008), `US.V4.EXTERNAL` (`4832e6ce...`, 10 inputs, RT-US-011), `US.V5.BALANCE_SHEET` (`e01eda0a...`, 10 inputs, RT-US-012). `US.V3.POLICY` dropped as written: no rule, RT-US-010 not registered; policy data fetched. Records from 2010 to 24 December 2026; identities pass (GDP contributions residual 0.05 points, assets minus liabilities and capital 0.0 USD m, net liquidity residual -0.009bn, current account residual -1.0 USD m); benchmarks recorded. `tests/test_step10.py` adds TEST-US-VECTOR-FREEZE, TEST-US-IDENTITIES, rule records and pages-held checks. 87 Python tests pass; full `desk build` and `npm run build` green; live objects stay 2 of 27.

## Next

C-21 holds the page layouts for policy, growth, balance sheet, external and equity backdrop until the new UI/UX spec arrives; their data and rules are done. Step 11 (stranger test) is removed as a gate and replaced by Tobi's own read. The next build item in the plan is step 12 (US vintages, golden values, claims history), then China after step 12. The hold on step 13 is ignored. The BLS JSON API keyless threshold blocks the older JSON-adapter series on a full fetch; moving them to flat files is a small repair before the next full fetch.

## Standing rules for every step

1. One step at a time. Each ends at its checkpoint: all tests pass, the build runs, one line in `docs/07_r_and_d_backlog.md`, a commit.
2. Copy the database before any migration.
3. The six frozen hashes never change. `TEST-FREEZE` runs at every checkpoint, with the tests from steps 1 to 5.
4. A route that fails becomes a gap row with its reason. Never a proxy, never a number from memory.
5. A failed test stops the step. Do not move a threshold to pass it.
6. No source outside `10_SOURCES.md` without adding a row there: address, terms, date read.
7. A new threshold is computed by script from stored data, then written, registered and used.
8. Push only at steps marked ship, or when Tobi asks.
9. Do not post `docs/01_scope_and_decisions.md` or the build prompt on GitHub. No force push or history rewrite unless Tobi explicitly directs it.
