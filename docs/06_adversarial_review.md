# Adversarial Review: Findings and Resolutions

Status: Round 3, 22 December 2026. This is a pre-mortem of the Stage 0 brief, written as a red-team review from a long-horizon, fundamentals-first lens. Its purpose is to attack the plan before time is spent building it. The owner reviewed the twelve findings and the resolutions below are recorded. The original label is retired because the project will be published online.

Verdict: the direction survives. Four changes are adopted: a state-read decision frame, a capped board with a "top five things that matter now" layer, non-negotiable point-in-time provenance, and a small first build with stage gates. The stop rule is deferred by the owner and no kill criteria are active.

---

## Resolution summary

| # | Finding | Resolution | Effect on the desk |
|---|---|---|---|
| 1 | No decision defined | Accept, reframed as state awareness | Primary question fixed: what state is the environment in, and what would change it? |
| 2 | Scope too wide | Accept | Sequence fixed US -> China -> Nigeria. Each module passes a usable gate before the next. No fourth country, no third commodity. |
| 3 | Macro is mostly noise for long-horizon equity owners | Accept with modification | Every variable carries a channel tag: earnings, discount rate, risk appetite, or context. Context is allowed but labelled. |
| 4 | Complexity creates false confidence | Accept | M0 board capped at five tiles per country. Top-five layer with written reasons and expiry. |
| 5 | Point-in-time is the crown jewel | Accept, non-negotiable | Bitemporal storage. No archive means "latest vintage only" and no historical claims. |
| 6 | Oil corrected, cocoa caution | Accept | Oil and cocoa are separate modules with explicit links into Nigeria. Cocoa is not a Nigeria macro driver. |
| 7 | Crypto fundamentals need a hard test | Accept for the crypto phase | Three questions per token, float and unlocks shown, separate risk bucket. |
| 8 | Graph engineering can become ontology theater | Accept | Typed edges (identity, causal, association, hypothesis after docs/09), small ontology, no graph database. |
| 9 | Charts can mislead | Accept | Visual QA checklist enforced. Distributions, windows, sample size, no dual axes, neutral colour. |
| 10 | Data quality traps | Accept | Breaks register in every variable record. No silent splice across definitions. |
| 11 | Asset-level gaps | Accept, deferred | Asset Lens fields reserved. Macro does not pretend to fill them. |
| 12 | No stop rule | Deferred by owner | Stop rule opened later. Stage gates remain as pause checks, not kill criteria. |

---

## 1. What decision does the desk change?

**Finding (high).** A dashboard that changes no decision is entertainment. "Is this worth trading?" is too broad to test.

**Owner steer.** The desk exists for market environment understanding and state awareness capability. It must not lock onto one individual asset.

**Resolution: accepted, reframed.** The desk is not asked to pick an asset. The decision it serves at this stage is:

> What state is the market environment in, and what would change it?

Every panel must either provide evidence for the current state or define a trigger that would change it. If it does neither, it is cut. The output is a state read with evidence, what is already priced, and invalidation points. The owner makes the asset call. Asset selection stays out of scope until the macro state layer is trusted.

**Effect.** The M0 board, cockpits, and thesis card all point at this question. No panel is justified by "it might be useful later".

---

## 2. Circle of competence and scope pressure

**Finding (high).** Three countries, two equity markets, crypto, oil, and cocoa is a wide circle for one person.

**Owner steer.** Sequence is United States, then China, then Nigeria.

**Resolution: accepted.** Keep the agreed scope, sequence it, and require each country module to pass a usable gate before the next starts. No fourth country and no third commodity without removing something.

A country module is usable when:

1. Each of the five board dimensions has at least one live series with complete provenance.
2. Missing and stale states render correctly and are visible.
3. One historical episode is explained using only data available at the time, from ALFRED live replay or agency release dates, with each value labelled latest-vintage-only where applicable.
4. The owner can explain the country's state in sixty seconds without notes.
5. Every state rule is documented and can be opened from the label.
6. The pipeline and export tests pass offline.

**Effect.** The first module is the United States. China starts only after the US module passes the gate. Nigeria starts only after China passes.

---

## 3. Macro is mostly noise for a long-horizon equity owner

**Finding (high).** Macro matters to equities through a narrow bridge. A macro dashboard can become a sophisticated excuse for market timing.

**Resolution: accepted with modification.** Every variable record carries a channel tag:

- `earnings`: nominal growth, margins, demand.
- `discount_rate`: real yields, term premia, risk premia.
- `risk_appetite`: liquidity, credit, positioning, volatility.
- `context`: explains the environment but does not map to an asset channel.

Every equity-facing panel must name its channel. Context panels are allowed because this is a macro desk, not an equity screen, but they are labelled as context and never dressed up as a trigger.

**Effect.** A `channel` field is mandatory in the variable record. The board groups or tags tiles by channel.

---

## 4. Complexity creates false confidence

**Finding (high).** Dozens of variables per country can make the owner feel informed while increasing confirmation bias.

**Resolution: accepted.** Add a mandatory "top five things that matter now" layer at the top of each country view. Each entry carries a written reason and an expiry date; it is reviewed every weekly refresh. Cap the M0 board at five tiles per country. The underlying framework can hold more variables, but they live in drill-down, not on the board.

Every variable must answer: what state would change, and what would the owner do differently? If nothing changes, the variable is context and is labelled as such.

**Effect.** The board is a summary with a spine, not a wall of charts. The top-five list lives in `config/board/US.yaml`, is hashed into `board.json` at each export, and its history is kept in git.

---

## 5. Point-in-time is the crown jewel

**Finding (medium, strongly positive).** Most retail dashboards fail on vintages.

**Resolution: accepted, non-negotiable.** Every historical claim and every backtest uses the vintage that was available then. Where a vintage archive exists (ALFRED for US series), it is replayed live with attribution and never stored, because FRED terms bar archiving. Where none exists, the desk stores snapshots from first fetch and labels the earlier history "latest vintage only". A series marked "latest vintage only" can appear in the current state read with the label, but cannot be used for historical theses or backtests. The desk's own vintage history starts on its first refresh.

**Effect.** The observation table is bitemporal. Every chart footer shows as-of and vintage. A revision view shows old value, new value, and difference.

---

## 6. Oil corrected, cocoa caution

**Finding (medium).** Oil is one fiscal and export channel in Nigeria, not the lens. The opposite error is possible with cocoa.

**Resolution: accepted.** Oil and cocoa are separate commodity modules. Both link into the Nigeria model where the channel is real. Cocoa is tracked because it is a required market and a West African supply story, not because it drives Nigerian macro. Its direct weight in Nigeria is small and the desk says so.

**Effect.** No commodity sits inside the Nigeria country model as a primary driver. Links are explicit edges with type and evidence.

---

## 7. Crypto fundamentals need a hard test

**Finding (high).** Fees, active addresses, and TVL can be vanity metrics. Many tokens have weak value accrual. Float and unlocks can dominate price.

**Resolution: accepted for the crypto phase.** Every asset in the registry must answer:

1. What does the token do?
2. Who pays for it?
3. How does value reach the holder?

Show circulating float and the unlock schedule next to market cap, not fully diluted value alone. Separate usage from speculation. Treat crypto as its own risk bucket with custody and regulatory risk. Schema portability is not a quality pass: each coin enters through the registry checklist with evidence.

**Effect.** The crypto schema gains a value-accrual section and a float and unlock view. Registry entries require a written evidence note.

---

## 8. Graph engineering can become ontology theater

**Finding (medium).** Arrows can look rigorous while the edges are guesses.

**Resolution: accepted.** Every edge is typed as identity or accounting, empirical, or hypothesis, and the type is visible. Hard identities are visually distinct from soft claims. Cycles are allowed in the causal graph and labelled as feedback loops. The ontology stays small: only concepts the desk actually shows. Two SQLite adjacency tables are enough; no graph database.

**Updated by the Round 3.5 method layer (docs/09, D24).** Edge types are now identity, causal, association, and hypothesis. "Empirical" is retired because it hid whether an effect is identified. A causal edge requires a claim card. The graph is acyclic in time: feedback loops are lagged edges in a time-unrolled graph, not same-period cycles. Selection is a node.

**Effect.** The transmission map reads typed edges from the store. An untyped edge is a bug. The map is a map of claims, not proof. Two SQLite adjacency tables are enough.

---

## 9. Charts can mislead as easily as they reveal

**Finding (medium).** Dual axes, truncated bars, cherry-picked windows, and point estimates without distributions mislead.

**Resolution: accepted.** The visual QA checklist in `docs/03_visualization_and_provenance.md` is enforced. Show distributions and base rates. Show sample size and window. No dual axes. Bars start at zero. Missing and stale are visible. Neutral colour. Every chart has a provenance footer.

**Effect.** Chart components share one footer and one QA contract. A chart that fails the checklist does not ship.

---

## 10. Data quality traps

**Finding (medium).** Nigeria GDP rebasing, parallel FX measurement, inflation basket changes, Chinese data credibility, and US revisions can break a naive history.

**Resolution: accepted.** Every variable record carries a breaks register and a vintage status. Never splice a series across a definition change without a flag. For Nigeria parallel FX, document source and method. For China, prefer official series, record credibility concerns, and cross-check with alternative proxies. For US revisions, keep vintages and show the revision.

**Effect.** Breaks and vintage status are mandatory fields. A splice without a break flag fails a data test.

---

## 11. The asset-level gaps the desk must eventually hold

**Finding (high for the asset phase).** A macro state is not enough to decide on a stock or a coin.

**Resolution: accepted, deferred.** Reserve the Asset Lens fields now, build none of them yet:

- Equities: moat, management, capital allocation, balance sheet, owner earnings, governance, price. For Nigeria also FX access, market liquidity, and disclosure quality.
- Crypto: token structure, unlocks, custody, regulation, value accrual.

Macro does not fill these gaps and the desk will not pretend it does.

**Effect.** The Asset Lens is a named future module. It is out of scope for the first three modules.

---

## 12. What would stop the project?

**Finding (high).** There is no stop rule. A dashboard can absorb unlimited time.

**Owner steer.** The stop rule will be opened later. Nothing is killing the project now.

**Resolution: deferred by the owner.** No kill criteria are active. Stage gates remain as definition-of-done checks: a stage that does not pass its gate pauses progress until it does. The stop rule is recorded as an open item for a later round.

**Effect.** The R&D backlog keeps the stop rule as an open question. No kill test is applied in Stage 0 or Stage 1.

---

## What survives and what changes

Survives: state awareness first, provenance on everything, country separation, neutral language, refusal to give signals, typed graph edges, statistical visualization.

Changes: the decision frame is a state read plus invalidation, not asset selection. The board is capped at five tiles and led by a top-five layer. Every variable carries a channel tag. The sequence is fixed US -> China -> Nigeria with usable gates. Point-in-time is non-negotiable. The stop rule is deferred.

The two main risks remain: building a beautiful desk that changes no read, and complexity that creates false confidence. Both are handled by the capped board, the top-five layer, the channel tags, and the usable gate.

---

## Owner answers recorded (22 December 2026)

1. Sequence: United States, then China, then Nigeria.
2. Stop rule: deferred; nothing is killing the project.
3. Review handling: resolutions above are accepted; do not publish the original label.
4. Build: from scratch, own stack. Stack details in `docs/08_stack_and_build_plan.md`.
5. Purpose: market environment understanding and state awareness, not locking onto an individual asset.
