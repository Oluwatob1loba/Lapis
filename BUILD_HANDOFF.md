# Lapis build handoff

Date: 27 December 2026. This file records where the build is and what the next step is. The source of truth for steps 5 to 24 is `LAPIS_WHOLE_PRODUCT_RETURN/08_BUILD_PLAN.md` (inside `LAPIS_WHOLE_PRODUCT_RETURN.zip`).

## Done

- Steps 1 to 5 of the whole-product plan. Step 5 repaired the trial ledger, backup retention, auction type groups, the closed-series state, expected release dates and board copy.
- Step 5 checkpoint: two builds in a row add no trial row; a backup restore test passed before pruning; 55 tests pass; six frozen hashes unchanged; board and rate page clean at 1280 and 420 px; steps 4 and 5 pushed (`18e75ec`).
- Step 6: route test from the laptop. 70 addresses opened once, 51 works, 19 blocked, 0 changed; 62 samples in `research/samples/`; full ledger, terms sentences, U-to-R resolutions and OPEN answers or defaults in `research/route_test_v1.md`. No adapter written. Step 6 is local only, not pushed.

## Next: step 7, object template from config

Work. `config/objects/US.OBJ.RATES.toml` (definition, eight line templates with a second form for missing data, dimensions, legs, gaps, composition, links, change list). `desk/export.py` writes `objects/<id>.json` including the eight lines as text. Shared blocks in `site/src/components/object/` (ObjectHeader, EightLines, VectorStrip, HorizonRow, MainChart, CrossSection, Composition, Links, Certainty, PricedIn, ReadChange, LegTable, RulePanel, StateBadge, GapRow) and one `ObjectPage.svelte` in order. Move the rate page onto it and remove `RatesComplex.svelte` when every fact appears. Charts: 10-year window, 20 and 80 lines, keyboard, text readout, table view. Colour and type changes in `site/src/app.css`. Playwright as a dev dependency and `site/tests/`.

Tests. `TEST-OBJECT-PAGE`, `TEST-FIRST-SCREEN`, `TEST-WORD-BUDGET`, `TEST-STATES`, `TEST-RP-A11Y`, `TEST-RP-CLICKS`, `TEST-NEUTRAL-COLOUR`, `TEST-PLAYWRIGHT`.

Checkpoint. The rate page renders from config, under 700 visible words, with the same numbers as before.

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
