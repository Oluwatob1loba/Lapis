# Problem definition, version 1.0

Status: the front door for the whole desk. Written 24 December 2026. It supersedes the Stage 0 brief v0.5 (`00_problem_definition.html`) and is the definition of what we are building. `docs/02_state_variable_framework.md` stays as the detailed variable inventory. Changes to this document are decisions, recorded in the project's decision log, which is kept locally and not published.

How to read it: sections 1 to 5 are the definition and standards in plain words. Sections 6 to 8 are scope, the per-piece detail and data rules. Sections 9 to 12 are done-tests, adaptation, open items and what changes in the current build.

---

## 1. The problem

A person who is not a macroeconomist wants to know what is going on in the world economy, well enough to be prepared when they see an opportunity or an imbalance. Today that knowledge sits in scattered releases, textbooks, jargon and other people's confidence.

The desk pulls it together. For whatever is in focus (an economy, a price, a yield, a currency, a commodity, an asset), it gives one credible and traceable picture: what it is, where it stands, which way it is moving, what it is made of, what is moving it, how sure we are, and what is already priced in.

It does not tell the person what to do. It makes them prepared to decide.

That is the whole product. Everything below is how.

### 1.1 The one job

Produce state awareness of the macro environment for whatever is in focus, on a 3, 6 and 12 month view, using free data, in a way that is credible, traceable, unbiased, and readable by a non-specialist.

State awareness is not a snapshot and not a forecast. It is the ability to say what is going on, why you think so, and how much weight to put on it. The phrase borrows from the standard structure of situational awareness: perceive the data, comprehend what it means, project what it implies for the horizon.

### 1.2 What the desk does, and only this

1. It collects free, relevant data and keeps every value with its source, date and vintage.
2. It turns each object into a state read: the same seven questions, answered with evidence.
3. It lets anyone walk from the headline to the raw number to the source, and lets anyone fork the whole thing for their own country or use case.

### 1.3 What the desk does not do

- No trade signals, no recommendations, no price targets, no "buy", "sell", "overweight".
- No verdict on the economy ("fine", "bad", "strong", "weak").
- No forecast presented as a fact. Scenarios are labelled and carry their assumptions.
- No black box. Every label and every driver has a written rule or claim card.
- No paid data in v0, no licensed advice, no execution, no intraday.

### 1.4 Who it is for

**The primary user.** Not a macro researcher. Limited time and attention. Wants to be prepared, not to become an economist. Wants the picture pulled together, the jargon translated, the sources visible, and the depth one click away. Wants to make their own calls.

**Anyone who forks it.** An industrial architect who wants to read Nigeria before deciding what to design for it. An importer or exporter who wants FX, inflation and trade in one place. A Nigerian trader who wants rates, NGX and the naira. A person with their own AI model who wants a documented, machine-readable foundation to build on.

**Not for** people who want a call, a tip, or a prediction.

### 1.5 The test of the product

A stranger opens the desk, picks any object, and within five minutes can say what is going on with it, why they think so, and where every number came from, without asking the author anything. If they cannot, the desk has failed, however pretty it looks.

---

## 2. State awareness, defined

**A state read** is the answer to seven questions about one object at one time, with the evidence for each answer. It is a vector of answers, not a word.

**A headline** is an optional one-line summary produced by a rule (for example "Rising"). What the current site calls a state label is a headline in this document.

**State awareness** is holding the state read and knowing how much weight to put on it.

### 2.1 The seven questions

| # | Question | What it answers | Evidence it uses | What it must not do |
|---|---|---|---|---|
| 1 | What is it? | Definition, unit, frequency, what it counts and what it leaves out. | The series record and definition. | Leave the definition implicit. |
| 2 | Where does it stand? | Level now against its own history and against comparable objects. | Distribution, long history, the window stated. | Show a number without context. |
| 3 | Which way is it going? | Change over 1, 3, 6 and 12 months; momentum; acceleration; breadth. | Transforms and history. | Pick one window and hide the others. |
| 4 | What is it made of? | Components, contributions, arithmetic identities. | Component series, formulas, contributions. | Hide a residual or call it "other". |
| 5 | What is moving it? | Candidate pushes, with evidence and a confidence word, and the type of link. | Timing, co-movement, claim cards, trial rows. | Assert cause without a design. |
| 6 | How sure are we? | Data quality, revisions, disagreement, model dependence, staleness, what would change the read. | Vintage records, cross-checks, model metadata. | Bury uncertainty in a footnote. |
| 7 | What is priced in? | Market-implied expectations, risk premia, the gap to the user's own view. Traded objects only. | Curves, forwards, breakevens, spreads. | Call a market price a forecast. |

Every state page ends with one more block, not a question but a discipline: **what would change this read**. Observable, dated conditions that would move the read (a threshold, a release, an event). It is not a forecast. It is a watch list the user can hold themselves to.

For non-traded objects question 7 is absent, not forced. Countries use the questions that matter to them.

### 2.2 A state is a vector, not a word

The desk will not compress the economy into a few labels. That was the mistake in the phrase "a few defined states", and it is corrected here.

- A headline appears only when a rule's inputs produce it. The rule may produce "mixed" or "not enough data". No slot is ever filled to make the board look complete.
- The number of headlines is whatever the rules produce. There is no target count and no cap on states.
- A headline is allowed only if the rule is written, the inputs are present, the headline adds something the numbers do not, and the full vector is one click away.
- The front page may group objects into a few domains for navigation. That is a menu, not a claim about the world. The menu can be five, eight or three; it is not a state count.
- **A few must be earned, not forced.**

### 2.3 Objects and levels

Everything in focus is an **object**: anything a person can ask "what is going on with X?" about.

- **Series**: one measured series, as published, plus its transforms (for example the daily 10-year constant-maturity yield).
- **Object**: a thing with a state read (the 10-year yield, US core inflation, the naira, cocoa).
- **Domain**: a navigation group of objects that answers a broad question (growth, inflation, policy and liquidity, external, market pricing). Domains are a menu.
- **Economy**: the domains of one country, plus its structural facts and data-quality notes.
- **Cross-object**: the links between objects (identity, hypothesis, association, causal). Built later.

Five rules keep the levels honest:

1. **Recursion.** An object's state read uses its components and series. A domain's read is a synthesis of its object reads. An economy's read is a synthesis of its domain reads.
2. **No higher level may assert what a lower level cannot show.** If the economy page says "inflation is rising", the inflation page and the component series must show it.
3. **Granularity.** The user can stop at any level. The board is the front door, the object page is where the read lives, the series is one click below.
4. **Objects earn their place.** A new object needs a free source, a definition and a state read. The list grows; the questions do not change.
5. **An object is a complex, not a single series.** No single instrument stands in for an object. The rates object is the whole rate complex: the policy rate and the expected path, the bill and the curve, real yields, breakevens, the term premium, the spreads, supply and demand at auction. A page for one instrument is a view inside the object, never the object. The same holds in every country: US growth is not payrolls, US inflation is not core CPI, Nigeria's external is not the official naira rate, oil is not the front-month price, cocoa is not one price series. Every object page states which legs exist, which are missing and which disagree.

### 2.4 The horizon

The horizon is 3, 6 and 12 months. It is the window over which the user will act and watch. It changes which measure each question reads:

- **Direction**: 1, 3, 6 and 12 month changes, and which one matters for the horizon.
- **Position**: where the current level sits against the history the user can compare with (10 years by default, or the full history; the window is stated).
- **Drivers**: which drivers operate on which horizon. A policy move shows in the 2-year yield in days and in CPI in 6 to 18 months.
- **Invalidation**: what would change the read within the horizon.

No forecast. The desk does not say what the 10-year yield will be in 12 months. It says what the yield is now, what it is made of, what is moving it, what is priced in, and what would change the read. That is what "state awareness on a 3, 6 and 12 month view" means.

### 2.5 Worked example: the 10-year yield, one leg of the US rates complex

23 December 2026. Numbers from the local store. This is the standard for every object. The 10-year is the anchor leg of the rates object, not the whole object: the rate complex covers the curve, real yields, breakevens, term premium, spreads, supply and the expected policy path. The same standard applies to each leg and to the complex as a whole.

| Question | Answer |
|---|---|
| What is it? | 10-year constant-maturity Treasury yield, nominal, percent per year, daily close. The price of lending to the US government for ten years. |
| Where does it stand? | 5.03%, 98.8th percentile of the last ten years. Near the top of the decade. |
| Which way is it going? | +89 bp over 12 months, -15 bp over 3 months, +11 bp over 1 month. Up a lot over a year, drifting down over the quarter. The horizon matters: the 12-month and 3-month reads point opposite ways. |
| What is it made of? | Nominal 5.03 = real 2.86 + breakeven 2.17. Real yield 99.1st percentile; breakeven 44.6th percentile, mid-range. Over 12 months: real +95 bp, breakeven -6 bp. Term premium 0.66% (90.6th percentile), -6 bp over 12 months and +20 bp over 6 months. The rise is a real-rate rise, not an inflation-expectations rise. Stripping the term premium leaves a model-implied risk-neutral yield of about 4.37%, the average short rate implied over ten years. |
| What is moving it? | Policy rate 4.14%; core CPI 3.56% at a 3-month annualised rate, core PCE 3.71%; unemployment 4.0%; payrolls +47k on a 3-month average; 2-year 4.86%, 3-month 4.46%; 2s10s +17 bp, down from +70 bp a year ago. Reading: a high real yield alongside a restrictive policy rate and sticky core inflation, with a flattened curve and a term premium near the top of its decade. Whether the term premium rise is supply, uncertainty or something else is a hypothesis, not a finding. |
| How sure are we? | The yield is a market price and is not revised. The decomposition is model-based: the term premium is an ACM estimate and moves with the model; the breakeven is a market price, not a forecast; the real yield carries a TIPS liquidity premium. The 10-year is the risk-free rate in dollars for that duration, not for everyone. |
| What is priced in? | The model-implied risk-neutral average short rate is about 4.37% over ten years; the breakeven prices inflation of about 2.17% a year. Those are break-evens, not forecasts. If the user's own view differs, that gap is the user's to judge. |
| What would change this read? | A sustained move in 2s10s back above +50 bp; a 10-year below 4.5% or above 5.5%; a term premium move not matched by real yields. Example thresholds, not yet rules. The actual thresholds will be written as rules and frozen before use. |

This is what "the state of the 10-year yield" means. Not the number. The number plus what it is made of, what moved it, what is uncertain, and what is already in the price.

---

## 3. Unbiased, operationally

The desk has no view it wants you to hold. That is the definition of unbiased here. It is a set of rules, not a tone.

- **U1 No verdict.** The desk never says good, bad, fine, strong, weak, risky, attractive, buy, sell, hold, overweight, underweight. It says what is, how much, since when, compared with what.
- **U2 Symmetry.** Easing and tightening, expansion and contraction, are described with the same depth and the same words. A magnitude word (high, low) is defined by a number, not by mood.
- **U3 Three inks.** Data, interpretation and rule look different on the page. A number is data. "The rise is mostly real yields" is interpretation and shows its evidence. A threshold is a rule and shows its version.
- **U4 Disagreement stays visible.** Two measures or two sources that disagree are both shown. They are not averaged into one.
- **U5 Missing is a state.** Missing, stale, provisional and revised are shown. No silent filling, no interpolation, no "latest available" pretending to be current.
- **U6 Vintage on everything.** Every value carries the date it refers to and the date it was published. A revised number never pretends it was known earlier.
- **U7 Rules are public.** Every headline and every driver has a written rule or claim card, versioned and hashed, readable on the site.
- **U8 Raw is one click away.** Every chart can be traced to its series, and every series to its source.
- **U9 No house forecast.** No forecast is shown as fact. A scenario is labelled, carries its assumptions, and is not a prediction.
- **U10 Same standard everywhere.** The US, China, Nigeria, commodities and assets are held to the same rules. Differences in data quality are disclosed; the standard is not lowered.

Two consequences that change the current build:

- **The desk does not rank what matters now.** An editorial top five is a house view in disguise. The user may pin objects; pins are personal, stored locally, never presented as the desk's view. The current "top five" block is retired under this definition.
- **Staleness is relative to the series, not a fixed number of days.** A series is stale when it is older than its normal publication lag. A 5-day-old daily series whose normal lag is 5 days is current, not stale. The threshold is set from the observed lag of each series.

What bias looks like, so it can be spotted: a house view; a forecast dressed as data; good and bad words; a cherry-picked window; silent filling; one source when two disagree; a composite that hides weak components; a ranking chosen by the author; a label that compresses away the vector; a truncated axis that flatters a story.

---

## 4. Traceable and credible, operationally

### 4.1 Two chains

**The data chain.** Screen value, to observation (date, value, status, published_at, vintage), to snapshot (sha256, URL, fetch time), to source agency. Every number on screen has this chain.

**The claim chain.** Headline or driver, to rule or claim card (id, version, sha256), to inputs and thresholds, to the document that defines them.

**The audit standard.** From any number on screen to its source in at most three clicks.

### 4.2 Reproducible

Same snapshots, same exports. Every export carries a build id and a generated time. The engine is deterministic. Tests guard the invariants that can be tested: no headline without a rule, no rule without a trial row, no data without a source, no causal edge without a card, no state record that uses data published after its as-of date.

### 4.3 Credibly arrived at

Credible does not mean correct. It means a reader can check how we got here, and we have not hidden the weak parts. The method rules:

- **Pre-registration.** A rule, model or edge test is written into `rule_trial` before the result is seen, including tests that fail.
- **Benchmarks first.** Every rule is scored against naive guesses: repeat last month's headline, always the most common headline. A rule earns its keep only where it beats them.
- **Real-time data.** Past state reads use only data published by that date. US vintages are backfilled from the Philadelphia Fed RTDSM where covered; China and Nigeria keep their own vintages from the first run.
- **Revision sensitivity.** The desk shows whether a read would change if the first release were used instead of the latest revision.
- **Frozen rules.** A rule's hash is fixed. Changing it without a new trial row fails the build.
- **No tuning.** Thresholds are not moved to make a headline look better.
- **Reported failures.** The benchmark report is published even when it is unflattering. The first US report says the headlines are persistent and lagging: repeating last month's headline is right in 53 to 93 percent of months, and after a flip the feature moved the same way three months later in only 20 to 40 percent of cases. That is reported, not hidden.
- **What the desk cannot know.** It says so. The desk is not a forecast and does not pretend to be one.

---

## 5. The causal layer

The desk describes state. It does not need to claim cause to be useful. Where it does link two things, the link is one of four types, and each type has to be earned.

| Type | Meaning | What it needs | Example |
|---|---|---|---|
| Identity | True by arithmetic or definition. | A formula. | Nominal yield = real yield + breakeven; GDP = C + I + G + NX; assets = liabilities + equity. |
| Hypothesis | A plausible mechanism, not tested. | A written prediction that could fail, and a test window. | Policy rate up 100 bp, 2-year yield up at least 50 bp within 3 months. |
| Association | A stable relationship in the data, not causal. | A pre-registered trial, out-of-sample stability, a multiplicity count. | None yet. |
| Causal | A claim about what would happen if something were changed. | An intervention or natural experiment, a contrast, a time zero, a design, and checkable assumptions. | High-frequency monetary surprises; oil supply shocks; weather shocks to cocoa. |

Why most macro links are not causal: everything moves together; policy responds to the economy; expectations move prices before data; reverse causality; omitted confounders; revisions; small samples; structural breaks. A regression with controls is not a design.

The graph is acyclic in time. Feedback loops are drawn as lagged edges. An edge cannot run backward in publication time: a cause published after the effect's decision date is invalid for real-time use.

**Balance sheets are the safe foundation.** They are identities, not causes: assets equal liabilities plus equity; national saving minus investment equals the current account; on the Fed's balance sheet the liability side includes reserves, the Treasury General Account and the reverse repo pool, and net liquidity is Fed assets minus the TGA and the reverse repo pool. Identities can be drawn without a causal claim, and they are the bridge to the later "how the pieces fit" layer. The books on the balance-sheet plumbing are the source for that layer.

**The interpretation layer comes later.** "What is this telling us is possible" (is AI spend continuing, is the TGA draining, is the environment risk-on) is not a state read. It is an interpretation built on top of state reads and the books. It will be labelled as interpretation, with its reasoning shown, and it will not be mixed into the state pages.

---

## 6. Scope

### 6.1 What is in, and why

| Piece | Why it is in scope | What it is | Status |
|---|---|---|---|
| United States | Reserve issuer; deepest free data; the template. | Economy. | Defined, built. |
| China | Manufacturing base of the world, in scope while it holds that role; second-largest economy. | Economy. | Defined, not built. |
| Nigeria | Home; first-hand context; thin markets; the data-poor test. | Economy. | Defined, not built. |
| Oil | Nigeria's fiscal and export channel; global demand and supply; in scope by decision. | Commodity. | Defined, not built. |
| Cocoa | West Africa; a required workstream; small weight in Nigeria's GDP. | Commodity. | Defined, not built. |
| US equities | Large and liquid; macro environment plus sector state. | Asset. | Defined with a boundary, not built. |
| NGX equities | Home market; thin and illiquid. | Asset. | Defined with a boundary, not built. |
| Crypto (BTC, ETH) | The one asset class where free data supports a state read; liquidity and adoption; stablecoins as a Nigeria FX channel. | Asset. | Defined, not built. |

### 6.2 What is out

Signals, recommendations, price targets, portfolio construction, execution, paid data, licensed advice, other countries for now, intraday and tick data, social sentiment, a charting platform.

### 6.3 Why assets come last, and what the boundary is

Free macro data cannot credibly say "buy this stock". The data that makes a company or a sector investable (filings, margins, cash flow, competition, management) is a different layer. The desk stops at the environment: the macro backdrop, the rates, the FX, the credit conditions, the sector's macro sensitivity. A user with their own company or sector data can add it, or hand the desk's exports to their own model.

Crypto is the exception, and it is why it starts with BTC and ETH: the data is free, and the drivers are macro-like (liquidity, adoption, supply schedule, leverage). Even there the desk reads state, not value.

### 6.4 The scope rule

The list is a starting point, not a permanent ontology. A country enters when it has a role in the global system the user cares about and free data to read it. It leaves when the role goes. That is why China is conditional on being the manufacturing base, and why the list can change without a redesign.

---

## 7. The definition per piece

Each piece below is defined at the level the problem definition needs: the objects, what each state read must answer, the free sources, the caveats and cross-checks, and the done-test. The thresholds and rules for a new piece are set at build time by the same method as the US: write the rule, pre-register it, benchmark it, freeze it. That is method, not definition.

### 7.1 United States

Built and live. 19 core series plus derived measures, five domain rules, 1,022 state records from 2010 to 2026, twelve edges with six claim cards, 33 tests. The board on 23 December 2026 reads: Growth and slack Expanding; Inflation Rising; Policy and liquidity Tightening with Ample liquidity; External stale on the day (last scored 22 December: Strengthening, High); Market pricing Range-bound. The daily record for External is stale because the broad dollar input is 5 days old. That is the missing-and-stale rule working. Whether 5 days is normal for that series is exactly what D48 settles: the stale threshold is set from each series' observed publication lag, not a fixed 3 days.

Objects: growth and labour; inflation; policy and liquidity; the external account and the dollar; the rate complex; the balance sheet (Fed assets, TGA, reverse repo, net liquidity).

Each object is a complex, not a series. The rate complex, as the worked case, covers: the policy rate and the expected path; the bill and the front end; the curve from 2y to 30y; real yields across the curve; breakevens and forward inflation; the term premium; curve spreads and shape (2s10s, 3m10y, 5s30s, curvature); supply and demand (auctions, dealer demand, foreign holdings, Fed holdings); and cross-checks (the dollar, credit spreads, policy expectations). Growth is not payrolls alone (output, income, hours, claims, participation, productivity). Inflation is not core CPI alone (headline, core, PCE, wages, expectations, components, shelter, services). External is not the broad dollar alone (trade, current account, TIC flows, the dollar against majors and EM). The balance sheet is not Fed assets alone (TGA, reverse repo, net liquidity, reserves). Each object page shows every leg, which are missing, and which disagree.

What is missing: object pages for every object (the core of v1.0; the rate complex is the first, with the 10-year yield as its anchor view), the RTDSM vintage backfill, revision sensitivity, primary adapters for claims, Fed assets and the broad dollar, golden values, a formal Playwright suite.

Done-test: met for the domain board; object pages pending.

### 7.2 China

**Why.** The manufacturing base of the world. Its credit cycle, property sector and external surplus move global demand and commodity prices, and its managed currency and capital controls are part of how the dollar system works.

**Objects and what each state read must answer:**

| Object | The read must answer | Primary free source | Caveats and cross-checks |
|---|---|---|---|
| Growth | How fast is activity growing, and what is carrying it: consumption, investment, exports, industry, services? | NBS (quarterly GDP, monthly industrial production, retail sales, fixed asset investment, PMI); Customs (trade); energy and railway freight. | GDP is smooth and politically managed. Cross-check with electricity, rail freight, PMI, credit, imports. FAI is gross and infrastructure-heavy. Retail sales undercounts services. |
| Prices | Is inflation easing, sticky or rising, and is it in goods, services, food or property? | NBS (CPI, PPI, GDP deflator, 70-city property prices). | Food share is high and the pork cycle matters. Core is low. PPI is the manufacturing price signal. Property indices are smoothed. |
| Credit and liquidity | Is credit expanding or contracting, where is it going, and what is the impulse? | PBoC (TSF stock and flow, M2, M1, loans); PBoC policy rates (7-day reverse repo, MLF, LPR), RRR, open market operations. | TSF is read by composition. Credit impulse is a derived measure: change in the 12-month flow over GDP. Local government financing vehicle debt is not fully in official statistics. |
| External and FX | Is the external constraint easing or binding, and is the currency under pressure? | SAFE (FX reserves, balance of payments); Customs (trade); PBoC (central parity); onshore CNY and offshore CNH. | Reserves include valuation effects. Capital flight is partly in errors and omissions. The currency is managed; the onshore-offshore spread is the pressure gauge. |
| Policy and fiscal | What is the stance, and what is forced next? | MOF (fiscal), PBoC (monetary), NBS (output); official Five-Year Plan and policy documents. | The augmented deficit is broader than the headline. Local government financing is opaque. Policy is top-down and can change abruptly. |
| Property | Where is the property cycle, and how is it transmitting to credit and activity? | NBS (prices, sales, starts, investment); PBoC (mortgage and developer credit). | Official price indices are smoothed. Developer distress is the key channel. Property is a large share of activity once related sectors are included. |
| Market pricing | What is priced in, and what is the risk premium? | China government bond yields and curve; CNY and CNH; CSI 300 and Hang Seng; credit spreads. | Capital controls limit arbitrage. The bond market is bank-dominated. Equity is retail-heavy and policy-sensitive. |
| Credibility | For every object: what is official, what is estimated, what is known to be smoothed, what disagrees? | The same sources plus independent cross-checks (IMF, World Bank, BIS, DBnomics). | No verdict on "trustworthy or not". Show what is official, what is estimated, and what disagrees. |

**Free sources checked on 24 December 2026:** NBS English site, PBoC and SAFE reachable. Customs returned a block to this machine, so trade data access is to verify at build. No China series has been fetched yet. DBnomics and the IMF and World Bank APIs are available for cross-checks.

**Done-test:** every object above has a state read; every series has a credibility note and a cross-check where one exists; missing is shown; the board and object pages are live; no China rule is scored across a break without a split.

### 7.3 Nigeria

**Why.** Home. First-hand context. Thin markets and patchy data make it the test of whether the framework works where the data is hard.

**Objects and what each state read must answer:**

| Object | The read must answer | Primary free source | Caveats and cross-checks |
|---|---|---|---|
| Growth | How fast is activity growing, and which sectors carry it? | NBS (quarterly real GDP, sector accounts, rebased series); Stanbic IBTC PMI. | 2025 rebasing: base year 2019; nominal GDP N205.09tn in 2019 and N372.82tn in 2024; 41.7% above the old 2019 estimate; real growth 3.38% in 2024; services 53.09%, agriculture 25.83%, industry 21.08%; informal sector 42.5%. Quarterly GDP is noisy. Oil output is a separate object. |
| Prices | Is inflation easing, sticky or rising, and what is driving it? | NBS (CPI headline, food, core, imported food, energy; rebased series). | CPI rebasing: base 2024 = 100, weights 2023, 934 items in 13 divisions, 201 items removed, 404 added. December 2025 showed a base-effect spike. Food is a large weight. FX pass-through is strong. |
| Monetary policy and rates | Is policy tight or loose in real terms, and what is the curve saying? | CBN (MPR, CRR, standing facilities, OMO, NTB auctions); FMDQ (FGN bond yields, curves); DMO (debt and auctions). | Transmission is weak and the market is short. The CBN has development-finance roles. Fiscal dominance through Ways and Means. |
| External and FX | Is the external constraint binding, and what is the naira doing? | CBN (NFEM official rate, reserves, trade); NBS (balance of payments); DMO (external debt). | June 2023 unification; the official rate is the NFEM volume-weighted average. The parallel rate is not in v0: nairarates.ng was checked and is not usable. Reserves include swaps. The FX market is rationed. |
| Fiscal | What is the fiscal position, and how much oil revenue does it need? | Budget Office, OAGF (FAAC), DMO (debt), NBS (revenue). | Oil revenue is volatile. Debt service is a large share of revenue. Subsidy and exchange-rate policy change the numbers. |
| Real economy and NGX | What is the real economy doing, and what is the market pricing? | NBS, CBN (credit), NGX (ASI, sectors), company filings. | NGX is thin and concentrated. Foreign participation is low. The index is not a macro indicator on its own. |
| Breaks register | Which structural breaks make the history non-comparable? | The register itself (D31). | June 2023 FX unification; May 2023 fuel subsidy removal; 2025 GDP rebasing; 2025 CPI rebasing. A state scored on fewer than 24 monthly observations after the latest break is provisional. |

**Free sources checked on 24 December 2026:** NBS, CBN, FMDQ and NGX reachable. DMO did not respond from this machine. No Nigeria series has been fetched yet. The NBS GDP rebasing document and the CPI rebasing details were read. DBnomics and the IMF and World Bank APIs are available for cross-checks.

**Done-test:** every object above has a state read; every series is live or visibly missing; the breaks register is complete; every post-break window under 24 months is marked provisional; the parallel rate is absent and says so; the board and object pages are live.

### 7.4 Commodities

**Oil.** The three shocks: supply, global demand, and oil-specific precautionary demand. The state read answers: where is the price and the curve (backwardation or contango); what are inventories doing (OECD, US, SPR); what is supply doing (OPEC+ production, spare capacity, non-OPEC, shale); what is demand doing (global, China, India); what is the shock mix. Free sources: EIA (prices, inventories, production), OPEC Monthly Oil Market Report, Baker Hughes rig count, FRED spot prices, World Bank Pink Sheet. Futures curves and ICE data are paid; the curve is read from the free front-month and a proxy where available. Caveat: a futures curve is a break-even, not a forecast; inventories are seasonal; OPEC compliance is opaque.

**Cocoa.** The state read answers: where is the price; what is supply doing in Côte d'Ivoire, Ghana, Nigeria, Cameroon and Ecuador; what is demand doing (grindings in Europe, Asia, North America); what are stocks doing (ICE certified, origin); what is the weather doing (El Niño, Harmattan); what are farmgate prices and exchange rates doing. Free sources: World Bank Pink Sheet (monthly cocoa), NOAA weather, national cocoa boards, FAO, company reports. ICCO is the standard and is paid: citation-only until a subscription is decided. Caveat: cocoa is a small share of Nigeria's GDP and is not a primary Nigeria macro driver; it is a required workstream on its own terms.

**Done-test:** both commodities have state reads; the ICCO licence default is respected; the oil shock mix is labelled a literature-based reading, not a causal claim; the cocoa page states its Nigeria weight.

### 7.5 Assets

**US and NGX equities.** The desk provides the macro environment and, where the data supports it, a sector state read (rates sensitivity, FX exposure, input costs, credit conditions). It does not pick stocks and does not say "investable". The company and sector layer (filings, margins, cash flow, competition) is separate and can be added by the user or their model. Free sources: SEC EDGAR and company filings, NGX filings, exchange prices. Done-test: the macro backdrop per country is live; a sector page exists only where the data is sufficient; no recommendation language.

**Crypto (BTC, ETH first).** The state read answers: where is the price and liquidity; what is adoption doing (active addresses, fees, flows); what is supply doing (issuance, unlocks, holders); what is leverage and positioning doing; what is the macro link (real rates, the dollar, liquidity); what is the structural risk (exchange, regulation, network). Stablecoins are a separate class and a Nigeria FX context series: reserves, peg, redemption, issuer, jurisdiction. Free sources: public chain data, exchange data, issuer reports, BIS and IMF papers. Caveat: 24/7 markets, high volatility, exchange data quality, stablecoin data gaps. Done-test: BTC and ETH state reads are live; the registry admits more coins by checklist; no meme coins; no price target.

---

## 8. Data rules

- **Free, public, official first.** No paid feeds in v0.
- **Every series carries a record:** id, definition, unit, frequency, seasonal adjustment, source, licence, publication lag, revision behaviour, vintage, caveats, cross-checks.
- **Primary is the system of record.** FRED and ALFRED are discovery and convenience reads and are never archived. DBnomics is a convenience and cross-check layer, clearly labelled. Primary agencies are stored.
- **Vintages.** First release and latest. RTDSM backfill where covered. China and Nigeria keep their own vintages from day one. Revision sensitivity is shown.
- **Missing, stale, provisional, revised are states.** No silent interpolation. No "latest available" pretending to be current.
- **One series, two sources.** If they disagree, show both.
- **Licensing.** Respect terms. FRED ephemeral. ICCO citation-only until a subscription is decided. No redistribution of licensed data.
- **Snapshots.** Content-addressed, gzip, URLs redacted, cumulative sources pruned to the latest.

---

## 9. What done looks like

Done is hard to picture for a desk like this. Here it is, at four levels.

**An object is done** when a person who has never seen it can open its page and, within five minutes, answer the seven questions, say what is uncertain, and reach the source of every number in at most three clicks. Missing, stale and provisional are shown where they apply.

**A country is done** when every object in its definition has an object page; every series in its registry is live or visibly missing; every rule is written, versioned, pre-registered and benchmarked; every structural break is in the register; every required cross-check is shown; the board links to every object.

**The desk is done (v1)** when the US, China, Nigeria, oil, cocoa, crypto (BTC and ETH) and the macro environment for US and NGX equities are live; a forker can add a country by config only; the daily build runs unattended with a log and a visible failure; a person with their own AI can read the exported JSON and build on it.

**The personal test:** by the start of 2027 the person using the desk does not feel pressed to understand all of macroeconomics to read the environment. The desk gives the picture. When depth is wanted, it is one click down.

Done is not the end of the dashboard. Done means the foundation is complete enough that adding a country, an object or a source is config, not a redesign.

---

## 10. How others adopt and adapt it

**The portable core** is the seven questions, the standards, the object model, the schema, the data contract and the link ladder. **The config** is the countries, series, rules and claim cards.

Four ways in:

1. **Use the public site.** Read the state pages. No account, no tracking.
2. **Take the exports.** The JSON and the SQLite schema are documented. A person or their AI can read them and build the parts that are missing.
3. **Fork the repo.** Add a country's series registry, rules and claim cards. Run the same engine and the same site. The engine is generic; the country is config.
4. **Take the schema.** Build your own front end on the same tables.

Worked examples of adaptation: an industrial architect reads Nigeria's growth, construction costs, credit, FX and energy, then adds their own sector data. An importer reads FX, inflation and trade. A Nigerian trader reads NGX, rates and the naira. An AI model reads the JSON and fills the gaps.

Licence: MIT for code and docs. Data stays under each source's terms. Nothing from ICCO is redistributed. Cite the desk if it helps.

What a forker must supply: a data source, series records, rules, claim cards and a board config. What they get: the engine, the schema, the site and the guards.

---

## 11. What this definition leaves open

- The thresholds and rules for China, Nigeria, commodities and assets. Set at build by the same method: write, pre-register, benchmark, freeze.
- The number of objects and headlines. It grows with the evidence. There is no cap.
- Whether to subscribe to ICCO. Default stays citation-only.
- Which coins after BTC and ETH. A registry with an inclusion checklist.
- The stop rule. Deferred (D18).
- Visual design. It evolves; the standards do not.
- A parallel FX source. Only with a verified, licensed source.
- The exact shape of the later interpretation layer. It is deliberately out of the state read.

These are implementation choices inside the definition, not holes in it.

---

## 12. What changes in the current build

The definition has consequences. These are the changes it forces, in order:

1. **Object pages become the product.** The board is the directory. Every object gets a state page with the seven questions. The rate complex is the first, with the 10-year yield as its anchor view, built from the worked example in section 2.5. An object page covers the whole complex, not one instrument.
2. **Headlines are demoted.** The five domain tiles stay as navigation. Their labels are headlines, not the state. The full read is one click away.
3. **The top five is retired.** Replaced by user pins, if the user wants them.
4. **Staleness is per series.** The stale threshold comes from each series' observed publication lag. The 23 December External record is the test case.
5. **Fix one evidence id.** The External rule labels the derived dollar features with the base series id. Under the traceability standard they must point to `US.S5.DOLLAR_BROAD_CHG3M` and `US.S5.DOLLAR_BROAD_PCT`.
6. **The README front changes** from the build log to this definition.
7. **The glossary grows** to cover the seven questions, the headline, the state read, the link types and the object levels.
8. **The US follow-ups continue** inside this definition: RTDSM vintage backfill, revision sensitivity, primary adapters, golden values, Playwright suite.

---

## Appendix A: what was read and checked

**The books used, and what each contributes.**

| Source | What it grounds in the definition |
|---|---|
| Naughton, The Chinese Economy | China's transition: state firms, credit, property, hukou, the limits of official data. |
| Pettis, The Great Rebalancing | China's saving-investment imbalance and the external surplus. |
| Obstfeld and Rogoff, Foundations of International Macroeconomics | The current account, intertemporal trade, exchange rates. |
| Eichengreen, Exorbitant Privilege | The dollar's role and the reserve-currency system. |
| Reinhart and Rogoff, This Time Is Different | Debt, inflation, financial repression, crises. |
| Ilmanen, Expected Returns | Risk premia and carry: what a market price contains. |
| Damodaran, Investment Valuation | The later asset layer: valuation is separate from the macro state. |
| Geman, Commodities and Commodity Derivatives | Term structure, storage and convenience yield for oil and cocoa. |
| Kilian, oil shock papers | The three oil shocks: supply, global demand, precautionary demand. |
| Hamilton, Time Series Analysis; Kim and Nelson, State-Space Models with Regime Switching | Regimes, filters, real-time probabilities. |
| Hyndman and Athanasopoulos, Forecasting | Benchmarks, evaluation, intervals. |
| Hernan and Robins, What If | The causal conditions: exchangeability, positivity, consistency, time zero. |
| Lopez de Prado, Advances in Financial Machine Learning | Overfitting, leakage, backtest hygiene. |
| Burniske and Tatar, Cryptoassets; the Princeton bitcoin book; BIS stablecoin papers (2026) | Crypto fundamentals and stablecoins as an FX channel. |
| Giannone, Reichlin and Small, Nowcasting | The ragged edge and real-time information. |
| Croushore and Stark, real-time data set papers | Vintages and revisions. |
| Global Money Notes 1 to 31 (Credit Suisse) | The balance-sheet plumbing: reserves, reverse repo, TGA, FX swaps. |
| BIS Annual Economic Report, June 2026 | Current global financial and macro context. |
| Biggs, Mayer and Pick, Credit and Economic Recovery | Credit as a flow and the credit impulse. |
| WTO, Oil Price Volatility (2010) | Oil price volatility and the commodity channel. |
| NBS, Rebasing of Gross Domestic Product (2025) | Nigeria's GDP rebasing facts used in section 7.3. |

**What was checked on 24 December 2026.**

- US: 19 of 19 core series live; 1,022 state records; 12 edges; 6 claim cards; 33 tests pass.
- Nigeria: NBS, CBN, FMDQ and NGX reachable. DMO did not respond from this machine. NBS homepage showed CPI 13.92% (base 2024 = 100). The GDP rebasing document was read: base 2019, N205.09tn in 2019, N372.82tn in 2024, 41.7% above the old 2019 estimate, real growth 3.38% in 2024, services 53.09%, agriculture 25.83%, industry 21.08%, informal 42.5%. CPI rebasing details from the NBS microdata page: base 2024 = 100, weights 2023, 934 items, 13 divisions.
- China: NBS English, PBoC and SAFE reachable. Customs returned 412 to this machine. No China series fetched yet.
- DBnomics API reachable; search returns IMF, World Bank and ILO series for Nigeria.
- ICCO terms from the 2026 order form: paid, internal non-commercial licence, no redistribution. Citation-only default stands.
- ACM term premium: live, daily, free.

**What is not verified yet.** Specific China and Nigeria series endpoints, their lags and their revision behaviour. These are verified at build, series by series, before a country is called done.
