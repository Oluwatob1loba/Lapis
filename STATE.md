# Lapis state

Date: 27 December 2026. Repo: `C:/Workbench/Tobi/Journal/Manual/Class/Macro_Desk`.

The whole-product definition arrived in `LAPIS_WHOLE_PRODUCT_RETURN.zip` (11 files plus `graph.json`). It defines 40 pages, 33 rules and 20 build steps from this repo to v1.0. Build steps 1 to 7 are done. The next step is step 8, the desk shell with all 40 routes.

## What is built and true on disk

- Commit `18e75ec` (step 5) pushed with step 4; step 6 (`research/` only) and step 7 are local commits through this checkpoint. Steps 1 to 7 are done, and step 7 is marked ship.
- 63 Python tests and 4 Playwright tests pass. Full `desk build` and `npm run build` green. Zero console errors at 1280 px and 420 px on the board and rate page, with no horizontal scroll.
- Step 7 object template: `config/objects/US.OBJ.RATES.toml` and `desk/objects.py` write `site/public/data/objects/US.OBJ.RATES.json`; `site/src/components/object/` holds the shared blocks and `ObjectPage.svelte` draws them in spec order. `RatesComplex.svelte` is removed. Rate page: 588 visible words (700 budget), 8 of 8 lines above the fold at 1280 by 800 and 6 of 8 at 420 by 900, secondary evidence closed by default with one-line summaries, 10-year chart with 20th and 80th percentile lines, keyboard navigation, text readout and table view. Every observed value, as-of date, status and benchmark in `rates.json` is unchanged from before step 7.
- Six frozen rule hashes unchanged: `US.T1` `f11864dc...`, `US.T2` `89bc4990...`, `US.T3` `0990aacd...`, `US.T4` `bf859848...`, `US.T5` `04db2a69...`, `US.R1` `0424e71f...`.
- Board on 24 December 2026: Growth and slack Expanding, Inflation Rising, Policy and liquidity Tightening / Ample (window: 10.2 years), External Strengthening / High (not stale), Market pricing Range-bound.
- Rate complex: 40 of 41 legs present; Credit spreads is the one named gap. TIC foreign holdings from October 2026, pre-2020 `mfhhis01` as a separate closed series with a break marker, Fed holdings of Treasuries from H.4.1, and auction results in three groups (nominal, inflation-protected, floating).
- Primary Fed H.4.1, Fed H.10, DOL claims and Treasury TIC routes run in parallel with FRED convenience reads. FRED stays `system_of_record`; `redistributable = false` until one clean week of agreement (Q6 default deny).
- Trial ledger: one trial per rule version and data policy, with `input_fingerprint`; 28 legacy copies marked `duplicate of`. Two builds in a row add no trial row.
- Backups: restore test passed; retention keeps 3 latest, one per day for 7 days, and one before each migration. Extra copies deleted, freeing 1.42 GB.
- Route test v1 (`research/route_test_v1.md`, 62 saved samples): 70 addresses opened once, 51 works, 19 blocked, 0 changed. Every U becomes R or a gap reason; OPEN-R06, R08, R10, W01 to W03 and W05 to W10 answered or left at default. OPEN-W06 (Census seventh China pair) and OPEN-R02 (RTDSM vintage date) answered. Default deny holds because NBS China, PBoC, NBS Nigeria, CBN, DMO and CFETS terms remain unread.

## Readiness

| Piece | Status | Ready to move on? |
|---|---|---|
| Steps 1 to 4 | Done (`f4d0066`, `cb3cf3d`, `3dcabe5`, `07ca644`) | Yes |
| Step 5 repairs | Done, pushed at checkpoint | Yes |
| Step 6 route test from the laptop | Done, `research/route_test_v1.md` and 62 samples | Yes |
| Step 7 object template from config | Done, checkpoint reached | Yes |
| Step 8 desk shell, all 40 routes | Next | READY, no decision needed |
| Steps 9 to 24 | Planned in `08_BUILD_PLAN.md` | After step 8, one step at a time |

## Standing defaults from the return

Tobi's nine edit lines in `00_COVER.md` have not been changed; defaults run. State words carry no colour in v1.0, China and Nigeria data collection waits for the US gate, the builder does not stop after step 11, one stranger tests up to three pages, BTC and ETH are the only coins, no paid cocoa data, no letter to NGX, light theme, English only. C-13, C-17 and C-20 are not applied.

No em dashes. No decisions log on GitHub.
