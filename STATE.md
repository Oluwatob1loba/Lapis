# Lapis state

Date: 27 December 2026. Repo: `C:/Workbench/Tobi/Journal/Manual/Class/Macro_Desk`.

The whole-product definition arrived in `LAPIS_WHOLE_PRODUCT_RETURN.zip` (11 files plus `graph.json`). It defines 40 pages, 33 rules and 20 build steps from this repo to v1.0. Build steps 1 to 8 are done. The US inflation page is live (step 9, first page, commit `38ed621`). Under owner directive C-21, the data and rules for steps 9 and 10 are built; page layouts for policy, growth, balance sheet, external and equity backdrop are held until the new UI/UX spec arrives. `US.V3.POLICY` is dropped as written.

## What is built and true on disk

- Steps 1 to 8 are done. Steps 6, 7 and 8 push together fast-forward at the step 8 checkpoint, which is marked ship. Commit `38ed621` (step 9 inflation page) is local, not pushed.
- 87 Python tests and 4 Playwright tests pass. Full `desk build` and `npm run build` green. Zero console errors at 1280 px and 420 px on all 40 routes and five redirects, with no horizontal scroll.
- Step 8b (UI/UX return, C-23): one shared library (`config/library/nodes.toml` 123 boxes, `links.toml` 186 links, `pairs_breaks.toml` 7 China pairs and 6 Nigeria breaks) and `site/public/data/library.json`. All 27 maps are visible before data, including not-built pages; `MapSection.svelte`, `CausalMap.svelte`, `SideCard.svelte` and `map_logic.js` provide the 8 tile lights, side card, push mechanics (arrows only, no numbers) and phone layout. L4 sign repaired to minus with the 2017 Federal Reserve note. Non-arithmetic links stay theory.
- Step 12 (US vintages, golden values, claims history): Philadelphia Fed RTDSM change-only rows (`origin='rtdsm'`, 5,564 rows across GDP, payrolls, unemployment and core CPI) stored locally with `license='local_only'`. `Book(vintage=True)`, `replay_as_of`, `revision_summary` enforce vintage-first replay for past labels; the live read stays latest-vintage. Question 6 on US inflation says "First and latest differ." and `revisions.json` exports labels, flags and counts only (550 revised observations across 4 series, 4 of 4 series), never vintage values. All 12 golden values in `tests/golden/us_2026-12.json` match, with the current account SAAR-to-quarterly-flow basis noted. DOL national SA initial claims history (1967 to 2026, 3,126 rows) stored as `origin='dol_history'`. Fed primary routes stay in parallel (2 of 7 clean days).
- Step 8 desk shell: `site/src/lib/routes.js` holds 40 routes (board, four homes, 27 object pages, eight reference pages) and five redirects. `site/src/App.svelte` provides the header, path line, help strip, search and footer. `Board.svelte` is the state table; `PlaceHome.svelte` serves all four homes; `NotBuilt.svelte` shows the eight questions, question 1 copy, planned legs and build step for the unbuilt objects; short first versions of the eight reference pages and `SeriesPanel.svelte` for `#/series/<id>`.
- Step 9 inflation page: `config/objects/US.OBJ.INFLATION.toml` and frozen rule `US.V2.INFLATION` (`84aafb35...`, trial RT-US-009) drive `site/public/data/objects/US.OBJ.INFLATION.json`. Eight lines, 8 dimensions with High/Mid/Low, 13 of 16 legs present, 3 named gaps, the October 2025 gap sentence in the readout, composition as a note ("Contributions not shown"), 4 links (1 identity, 2 hypotheses, 1 association), first load under 300 KB, under 700 visible words. `InflationCockpit.svelte` removed. Shared blocks updated: association link count, row_head option, svg-off cross section, note-only composition.
- Steps 9 and 10 data and rules (C-21): 21 series added (93 in the export): EFFR target range low and high (same NY Fed answer), SOFR, GDP contributions (BEA T10102), real GDI (T11701), real income less transfers (T20600), real consumption (T20803), weekly hours (CES0500000002), JOLTS openings rate (JTS000000000000000JOR), productivity (PRS85006091), trade exports and imports, current account, receipts and payments (T40100), nominal GDP (T10105), corporate profits (T11200), H.4.1 total liabilities and capital (RESPPL_N.WW, 1,253 weeks, equals total assets to the dollar). `desk/adapters.py` adds `fetch_effr_many`, `fetch_sofr`, quarterly periods for BLS flat files and the new H.4.1 spec. `desk/migrate.py` uses documented lag days as assumed dates for weekly and monthly series without a calendar rule (H.4.1 +1 day, H.10 +3, TIC +45, DOL +5).
- Rules frozen: `US.V1.GROWTH` (`252f3df9...`, 14 inputs, RT-US-008), `US.V4.EXTERNAL` (`4832e6ce...`, 10 inputs, RT-US-011), `US.V5.BALANCE_SHEET` (`e01eda0a...`, 10 inputs, RT-US-012). Six earlier hashes and `US.V2.INFLATION` unchanged. `US.V3.POLICY` has no rule; RT-US-010 is not registered.
- Records from 2010 to 24 December 2026 in `v_state_current`: Growth High (GDP 4.3%, 80th of 40 quarters; payrolls 47k, 12th, Low; unemployment 4.0%, Mid; claims lowest in 10 years, Low; contributions sum 4.25 against GDP 4.3, residual 0.05), Balance sheet Mid (total assets USD 6,749.7bn; assets minus liabilities and capital 0.0; net liquidity residual -0.009bn; overnight reverse repo 9.9bn, flag F3 active), External High (broad dollar 125.88, 94.8th; 3-month change +5.47%; current account residual -1.0 USD m). Benchmarks recorded on each trial: V1 hit 24.2% on 33 changes, chance 33.6%; V4 hit 50.0% on 16, chance 54.0%; V5 hit 85.7% on 7, chance not computed.
- Live objects: 2 of 27 (`US.OBJ.RATES`, `US.OBJ.INFLATION`). Policy, growth, balance sheet, external and equity backdrop configs stay `not_built` per C-21.
- Visible words after step 9: board 250 (350 budget), homes 283 (US), 197 (China), 242 (Nigeria), 120 (global) against 400, method 557 against 900. First load under 300 KB on every page type.
- Six frozen rule hashes unchanged: `US.T1` `f11864dc...`, `US.T2` `89bc4990...`, `US.T3` `0990aacd...`, `US.T4` `bf859848...`, `US.T5` `04db2a69...`, `US.R1` `0424e71f...`. Vector hashes: `US.V2` `84aafb35...`, `US.V1` `252f3df9...`, `US.V4` `4832e6ce...`, `US.V5` `e01eda0a...`.
- Board on 24 December 2026: Growth and slack Expanding, Inflation Rising, Policy and liquidity Tightening / Ample (window: 10.2 years), External Strengthening / High (not stale), Market pricing Range-bound. China and Nigeria cells are Not built and link to their object pages.
- Rate complex: 40 of 41 legs present; Credit spreads is the one named gap. TIC foreign holdings from October 2026, pre-2020 `mfhhis01` as a separate closed series with a break marker, Fed holdings of Treasuries from H.4.1, and auction results in three groups.
- Primary Fed H.4.1, Fed H.10, DOL claims and Treasury TIC routes run in parallel with FRED convenience reads. FRED stays `system_of_record`; `redistributable = false` until one clean week of agreement (Q6 default deny).
- Trial ledger: one trial per rule version and data policy, with `input_fingerprint`; legacy copies marked `duplicate of`. Two builds in a row add no trial row. Planned trial rows seeded before their rule existed receive the frozen hash when the rule is written.
- BLS JSON API is blocked by the daily keyless threshold; BLS series go through flat files on `download.bls.gov` with the project user agent. Existing JSON-adapter series will fail on a full fetch until they move to flat files.
- Route test v1 (`research/route_test_v1.md`, 62 saved samples): 70 addresses opened once, 51 works, 19 blocked, 0 changed. Every U becomes R or a gap reason; OPEN-R06, R08, R10, W01 to W03 and W05 to W10 answered or left at default. Default deny holds.

## Readiness

| Piece | Status | Ready to move on? |
|---|---|---|
| Steps 1 to 4 | Done (`f4d0066`, `cb3cf3d`, `3dcabe5`, `07ca644`) | Yes |
| Step 5 repairs | Done, pushed at checkpoint | Yes |
| Step 6 route test from the laptop | Done, `research/route_test_v1.md` and 62 samples | Yes |
| Step 7 object template from config | Done, checkpoint reached | Yes |
| Step 8 desk shell, all 40 routes | Done, checkpoint reached, marked ship | Yes |
| Step 9 US inflation page | Done, commit `38ed621`, local | Yes |
| Steps 9 and 10 data and rules | Done (C-21): V1, V4, V5 frozen, identities pass, benchmarks recorded | Layouts held for the new UI/UX spec |
| Step 11 stranger test | Removed as a gate by C-21; Tobi's own read replaces it | Yes |
| Step 8b shared library and all 27 maps | Done (C-23), 100 tests passed at checkpoint | Yes |
| Step 12 US vintages, golden values, claims history | Done (C-24), 105 tests pass | Yes, China may start |
| Steps 13 to 24 | Planned in `08_BUILD_PLAN.md`; hold on step 13 ignored by C-21; China starts after step 12 | One step at a time |

## Standing defaults from the return

Tobi's nine edit lines in `00_COVER.md` have not been changed; defaults run. State words carry no colour in v1.0, the builder does not stop after step 11, BTC and ETH are the only coins, no paid cocoa data, no letter to NGX, light theme, English only. C-13, C-17 and C-20 are not applied. Saving China and Nigeria source pages (C-20) remains Tobi's decision and is not part of step 9. C-21: stranger gates removed, Tobi is the first user, V3 dropped as written, China starts after step 12.

No em dashes. No decisions log on GitHub.
