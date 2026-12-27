# Lapis build handoff

Date: 27 December 2026. This file records where the build is and what the next step is. The source of truth for steps 5 to 24 is `LAPIS_WHOLE_PRODUCT_RETURN/08_BUILD_PLAN.md` (inside `LAPIS_WHOLE_PRODUCT_RETURN.zip`).

## Done

- Steps 1 to 5 of the whole-product plan. Step 5 repaired the trial ledger, backup retention, auction type groups, the closed-series state, expected release dates and board copy.
- Step 5 checkpoint: two builds in a row add no trial row; a backup restore test passed before pruning; 55 tests pass; six frozen hashes unchanged; board and rate page clean at 1280 and 420 px; steps 4 and 5 pushed.

## Next: step 6, route test from the laptop

Work. A list of every address marked U in files 05, 06 and 07 of the return. Open each once from this laptop. Record status, content type, size, date and a saved sample in `research/route_test_v1.md` and `research/samples/`. Read the terms page of each owner and record the sentence that applies.

Files. `research/` only. No adapter.

Tests. None. Output is a table: works, blocked, changed, terms.

Checkpoint. Every U becomes R or a gap reason. OPEN-R06, R08, R10, W01 to W03 and W05 to W10 get an answer or a default. If a site refuses the laptop, try once on another day, then use the default in `07_RULES_DATA_SOURCES.md` section 8.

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
