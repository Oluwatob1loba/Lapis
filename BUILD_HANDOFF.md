# Lapis build handoff

Date: 27 December 2026. This file records where the build is and what the next step is. The source of truth for steps 5 to 24 is `LAPIS_WHOLE_PRODUCT_RETURN/08_BUILD_PLAN.md` (inside `LAPIS_WHOLE_PRODUCT_RETURN.zip`).

## Done

- Steps 1 to 5 of the whole-product plan. Step 5 repaired the trial ledger, backup retention, auction type groups, the closed-series state, expected release dates and board copy.
- Step 5 checkpoint: two builds in a row add no trial row; a backup restore test passed before pruning; 55 tests pass; six frozen hashes unchanged; board and rate page clean at 1280 and 420 px; steps 4 and 5 pushed (`18e75ec`).
- Step 6: route test from the laptop. 70 addresses opened once, 51 works, 19 blocked, 0 changed; 62 samples in `research/samples/`; full ledger, terms sentences, U-to-R resolutions and OPEN answers or defaults in `research/route_test_v1.md`. No adapter written. Step 6 is local only, not pushed.

- Step 7: object template from config. `config/objects/US.OBJ.RATES.toml` and `desk/objects.py` write `site/public/data/objects/US.OBJ.RATES.json` from `desk/export.py`; shared blocks in `site/src/components/object/` and one `ObjectPage.svelte` draw them in order; `RatesComplex.svelte` removed. Step 7 checkpoint: 588 visible words at 1280 by 800 (under 700), 8 of 8 lines above the fold at 1280 and 6 of 8 at 420 by 900, all observed values and the benchmark unchanged, 63 Python tests plus 4 Playwright tests pass, six frozen hashes unchanged. Step 7 is marked ship; steps 6 and 7 push together fast-forward.

## Next: step 8, desk shell

Work. All 40 routes and five redirects in `site/src/App.svelte` and `site/src/lib/routes.js`. Header, path line, footer, search. The board as a state table, `site/src/components/Board.svelte`. Four homes, one component. Pages with no data show "Not built": the seven questions, question 1 copy, planned legs, and the step number. Short first versions of the eight reference pages; links, calendar and glossary reuse what exists. Help strip. Data: `board.json` in the new shape from `desk/export.py`; `config/objects/*.toml` stubs with name, definition and place for all 27.

Tests. `TEST-PAGE-COUNT`, `TEST-BOARD-MATRIX`, `TEST-STATES`, `TEST-PLAYWRIGHT` on all routes.

Checkpoint. A stranger who opens the site can say what the whole desk covers and what is not built.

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
