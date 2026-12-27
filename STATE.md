# Lapis state

Date: 27 December 2026. Repo: `C:/Workbench/Tobi/Journal/Manual/Class/Macro_Desk`.

The whole-product definition arrived in `LAPIS_WHOLE_PRODUCT_RETURN.zip` (11 files plus `graph.json`). It defines 40 pages, 33 rules and 20 build steps from this repo to v1.0. Build steps 1 to 5 are done. The next step is step 6, the route test from the laptop.

## What is built and true on disk

- Commit `07ca644` (step 4) plus the step 5 repair commit on top. Steps 1 to 5 are committed locally and pushed together at the step 5 checkpoint.
- 55 tests pass. Full `desk build` and `npm run build` green. Zero console errors at 1280 px and 420 px on the board and rate page, with no horizontal scroll.
- Six frozen rule hashes unchanged: `US.T1` `f11864dc...`, `US.T2` `89bc4990...`, `US.T3` `0990aacd...`, `US.T4` `bf859848...`, `US.T5` `04db2a69...`, `US.R1` `0424e71f...`.
- Board on 24 December 2026: Growth and slack Expanding, Inflation Rising, Policy and liquidity Tightening / Ample (window: 10.2 years), External Strengthening / High (not stale), Market pricing Range-bound.
- Rate complex: 40 of 41 legs present; Credit spreads is the one named gap. TIC foreign holdings from October 2026, pre-2020 `mfhhis01` as a separate closed series with a break marker, Fed holdings of Treasuries from H.4.1, and auction results in three groups (nominal, inflation-protected, floating).
- Primary Fed H.4.1, Fed H.10, DOL claims and Treasury TIC routes run in parallel with FRED convenience reads. FRED stays `system_of_record`; `redistributable = false` until one clean week of agreement (Q6 default deny).
- Trial ledger: one trial per rule version and data policy, with `input_fingerprint`; 28 legacy copies marked `duplicate of`. Two builds in a row add no trial row.
- Backups: restore test passed; retention keeps 3 latest, one per day for 7 days, and one before each migration. Extra copies deleted, freeing 1.42 GB.

## Readiness

| Piece | Status | Ready to move on? |
|---|---|---|
| Steps 1 to 4 | Done (`f4d0066`, `cb3cf3d`, `3dcabe5`, `07ca644`) | Yes |
| Step 5 repairs | Done, pushed at checkpoint | Yes |
| Step 6 route test from the laptop | Next | READY, no decision needed |
| Steps 7 to 24 | Planned in `08_BUILD_PLAN.md` | After step 6, one step at a time |

## Standing defaults from the return

Tobi's nine edit lines in `00_COVER.md` have not been changed; defaults run. State words carry no colour in v1.0, China and Nigeria data collection waits for the US gate, the builder does not stop after step 11, one stranger tests up to three pages, BTC and ETH are the only coins, no paid cocoa data, no letter to NGX, light theme, English only. C-13, C-17 and C-20 are not applied.

No em dashes. No decisions log on GitHub.
