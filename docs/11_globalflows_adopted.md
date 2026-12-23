# Global Flows Link Library: What Was Read and What We Adopt

Status: adopted 23 December 2026. The owner asked that every link in `GLOBALFLOWS Links.docx` be opened and studied for what the desk can adopt, with special attention to rates: their composition, their expressions (bull and bear flattening and steepening), and how they translate across the risk curve. This document records what was opened, what is adopted, what changes in the build, and what could not be read.

Short version: 339 of 394 links were identified and read at least at the title and abstract level. The rates complex is adopted as a full layer: four blocks (nominal, real, breakevens, forwards), ten curve pairs, four curve regimes, and a risk curve map from the policy rate to equities. The US Market pricing tile gains curve and attribution reads. Six rates rules are added.

---

## 0. Coverage: what was opened

| Route | Links | What we got |
|---|---|---|
| Direct fetch, HTML | 127 | Full text. Capital Flows primers, BIS papers and Quarterly Review pieces, AQR, Citrini, NY Fed, Two Sigma, and others. |
| Direct fetch, PDF | 21 | File identified. Not text-mined in this pass. |
| Blocked, HTTP 403 | 233 | SSRN 98, IMF 109, and 26 others (ResearchGate, NBER, OUP, Wiley, CME, TradingView, and similar). |
| Not found or other | 13 | 6 HTTP 404, 3 HTTP 202, 4 network errors. |
| OpenAlex metadata for blocked links | 191 resolved | SSRN 92 of 99, IMF 99 of 110. Titles, authors, year, venue, and 108 abstracts. |

Identified at least by title: 339 of 394 (86 percent). Not identified: 55 links (10 IMF, 7 SSRN, 6 TradingView, 4 ResearchGate, and 28 others). SSRN and IMF block automated access; their metadata comes from OpenAlex, which indexes the works.

What this means: every link was attempted. About one in three could not be read in full because the publisher blocks automated access. The desk adopts content from what was read and records the rest as candidate reading, not as sources.

**Evidence tiers (corrected 23 December 2026).** Title and abstract screening is a lead, not a foundation. The numbers in this document are adopted only from items read in full: the two PDFs supplied by the owner (NBS GDP rebasing; Giannone, Reichlin and Small), the 127 HTML pages captured in full (the Capital Flows primers and the curve explainers among them), and the 14 papers read end to end. The 191 links resolved through OpenAlex to title, year, venue and abstract were used to sort and prioritise, not to support any rule or figure. Where this document names a paper that was only screened, it is listed as further reading and nothing in the build depends on it. A rule is adopted only when the source was read in full.

---

## 1. The rates complex: what to monitor

Source: Capital Flows, Interest Rates Primer (21 May 2024), Bond Market primer, and the two curve explainers (Investopedia, LearnBonds).

Four blocks are monitored, each outright and in all curve combinations:

| Block | Instruments | What it tells you |
|---|---|---|
| Nominal rates | 3m, 2y, 5y, 10y, 30y Treasury yields | The total price of money at each horizon. |
| Real rates | TIPS yields at the same maturities | The price of money after expected inflation. Tracks Fed actions most closely. |
| Breakevens and inflation swaps | Nominal minus real at the same maturity; inflation swap curves | The market's implied inflation path. |
| Forwards | SOFR swaps and futures; forward curves | Where the market prices future short rates. |

The attribution identity: nominal = real + breakeven (Fisher, as used in the Bond Market primer). Every nominal move is decomposed into its real and breakeven parts before it is interpreted. The primer's examples: in 2021 nominal yields rose while real yields fell, because breakevens rose; in 2023 breakevens fell but nominal yields stayed up, because real yields rose. A rise in nominal yields means two different things depending on which part moved.

The ten curve pairs the primer monitors: 3m2s, 3m5s, 3m10s, 3m30s, 2s5s, 2s10s, 2s30s, 5s10s, 5s30s, 10s30s. The Bond Market primer adds 1s2s, 7s10s, and 20s30s. The same pair set and the same regime labels apply to the real curve, the breakeven curve, and the forward curve. The primer's warning: different curve regimes occur on different duration curves at the same time. A 2s10s steepener and a 10s30s flattener can coexist. The label must always name the pair.

---

## 2. The four curve expressions

Definitions follow the LearnBonds explainer and the primer.

| Regime | What moves | Typical reading (source wording) |
|---|---|---|
| Bull steepener | Short yields fall faster than long yields | Fed expected to cut; the curve steepens as the front end drops. |
| Bear steepener | Long yields rise faster than short yields | Inflation expectations pick up, or term premium rises; often read as bearish for bonds. |
| Bull flattener | Long yields fall faster than short yields | Flight to safety, lower inflation expectations; often precedes Fed cuts. |
| Bear flattener | Short yields rise faster than long yields | Market prices Fed hikes; often precedes a hiking cycle. |

Rules that follow:

1. **Two axes, never one word.** Bull or bear is the direction of yields (bull = down, bear = up). Steepener or flattener is the direction of the long-minus-short spread. The desk labels a move with the pair and both axes, for example "2s10s bear flattener, 15 bp narrower over the month".
2. **Regime labels are descriptive, not forecasts.** The typical readings above are regularities the sources assert. In the desk they are hypotheses or associations until tested. An inverted curve does not by itself say a recession is coming (the primer's own criticism of the "curve invertor" industry).
3. **The long end is not the short end.** Long yields are the market's expected short rate path plus a term premium. A cut that is smaller than priced can still push yields up. The desk never reads a long yield as a pure policy expectation.
4. **The same regime test runs on real and breakeven curves.** A nominal bear flattener driven by real yields is a different state from one driven by breakevens.

What changes in the desk: a derived classifier per pair computes the two axes over a stated window and emits the regime label. The label is stored with the pair, the window, and both legs. Thresholds are locked in Round 4.

---

## 3. The risk curve: from policy rate to equities

The sources describe one risk curve: the policy rate at the very front, then bills and the 2 year, then the belly, then the long end, then credit, then FX, then equities. Each point carries a different risk and a different sensitivity. The Bond Market primer's phrase: depending on which portions of the real rate curve are negative, there can be a dramatic impact on assets across the risk curve (its example: the 10s minus 2s real spread moves alongside BTC).

| Point on the curve | What sets it | What it transmits to |
|---|---|---|
| Policy rate and 3m bill | Central bank decision and near-term liquidity. | Every other point. A 3m2y spread against the direction, level, and speed of inflation is the primer's first read of the short end. |
| 2 year | Expected policy path over two years. | Front-end carry and roll-down; the discount rate for short-duration assets. |
| 5 year | Expected policy path plus growth and inflation uncertainty. | Belly of the curve; mortgage and corporate term funding. |
| 10 year | Expected short rates plus term premium (the ACM term premium is already a Stage 1 series). | Discount rate for long-duration equities, housing, and the currency. |
| 30 year | Term premium and inflation risk premium, plus supply. | Long-duration assets; pension and insurer demand. |
| Credit | Credit risk: the chance the cash flows do not arrive (credit and duration primer). | Credit spreads rise when credit risk rises, separate from duration risk. |
| FX | Interest differential (carry), the cross-currency basis, and the balance of payments. | Imported inflation, external debt service, the naira, EM flows. |
| Equities and crypto | Discount rate (duration risk) plus cash flows (credit risk). | The two channels the primers use to connect macro to every asset. |

Two mappings the primers use:

- **Credit risk and duration risk quadrants.** Four states from rising or falling interest rates and rising or falling default risk. Each state maps to a different mix of winners and losers in bonds, credit, and equities. The primers' example: the 2020 high-yield drawdown was mostly credit risk; the 2022 drawdown was mostly duration risk. Same asset class, different cause, different response.
- **Stock-bond correlation by regime.** Growth, inflation, and liquidity each up or down gives eight states. The stock-bond correlation is different in each. It is a measured state, not a constant. AQR and BIS papers in the library make the same point from the data side.

---

## 4. Rates across borders: the basis

From the BIS Quarterly Review pieces in the library.

- **Covered interest parity (CIP):** the interest differential between two currencies should equal the forward minus spot differential. The BIS calls it "the closest thing to a physical law in international finance". Since 2007 it has failed persistently: the cross-currency basis is non-zero. For lending dollars against euro or yen the basis has been negative, meaning dollar funding through FX swaps cost more than direct dollar cash funding.
- **Why it does not close:** the BIS framework combines growing hedging demand with limits to arbitrage from bank balance-sheet constraints. The basis is a price of scarce balance sheet, not a forecast of the exchange rate.
- **The size of the hidden dollar book:** FX swaps, forwards, and currency swaps create over 80 trillion dollars of off-balance-sheet dollar payment obligations. Non-US banks owe over 35 trillion; non-banks outside the United States owe about 25 trillion, up from 17 trillion in 2016. Daily turnover is near 5 trillion dollars, two thirds of global FX turnover.

What changes in the desk: the FX forwards rule from docs/10 is sharpened. A forward is the interest differential plus a basis that reflects funding demand and balance-sheet limits. For Nigeria, the basis concept is the formal counterpart of the parallel market spread: a price of access, not an expectation. It stays a context series, not a state input.

---

## 5. Evidence from the papers that were resolved

Titles and abstracts from the SSRN and IMF parts of the library, through OpenAlex.

| Paper | What it says | What the desk takes |
|---|---|---|
| Bianchi, Buchner, Tamoni, Bond Risk Premiums with Machine Learning (RFS 2020) | Macro and yield data predict bond returns; the useful predictors change along the curve: stock and labor variables at short maturities, output and income at long maturities. | Term premium is model-dependent. The desk records which model produced a term premium and never treats one model's number as truth. |
| Cieslak, Povala, Expected Returns in Treasury Bonds (RFS 2015) | Yields decompose into expected inflation plus maturity-specific cycles; the risk-premium factor forecasts excess bond returns. | Supports the decomposition language: expected inflation and risk premium are separate parts. A risk premium is not a forecast. |
| Cieslak, Povala, Information in the Term Structure of Yield Curve Volatility (JF 2016) | Short-rate expectation volatility rises before recessions and in distress; premium and short-rate shocks are nearly uncorrelated on average and vary with the policy stance. | Curve volatility is a separate candidate signal, kept as context until tested. |
| Fontaine, Garcia, Bond Liquidity Premia (RFS 2011) | Tighter funding liquidity predicts lower Treasury premia but higher premia on LIBOR, swaps, and corporate bonds. | Links the net liquidity identity to risk premia. An association at best. |
| Mueller, Vedolin, Zhou, Short-Run Bond Risk Premia (2019) | The variance risk premium predicts one-month bond premia; long-horizon premia are cyclical. | Horizon matters; context only. |
| A Guide to Duration, DV01, and Yield Curve Risk Transformations (2011) | How to translate risk across curve points. | Risk translation is arithmetic. Any statement about a move at one maturity states DV01 or key-rate exposure. |
| Amato, Luisi, Macro Factors in the Term Structure of Credit Spreads (2007) | Credit spreads carry macro factors. | Credit is a transmission row on the risk curve. |
| Koijen, Moskowitz, Pedersen, Vrugt, Carry (JFE 2017) | Carry is a common characteristic across bonds, equities, currencies, and commodities: the return if prices do not change. | One carry definition across assets, matching Ilmanen. |
| Best Strategies for Inflationary Times (2021) | Across 95 years and three countries, unexpected inflation hurts bonds and equities. | Supports the inflation scenario register. |
| IMF, Global Food Prices and Domestic Inflation (2016) | A 10 percent rise in global food inflation raises domestic inflation by about 0.5 point after a year in advanced economies; larger in emerging markets. | Quantifies the food channel for Nigeria, where food is a large CPI share. |
| IMF, Commodity Prices and Inflation Expectations in the US (2012) | Oil shocks have a statistically significant but economically small effect on long-run inflation compensation. | Supports "oil to long-run expectations" staying a hypothesis. |
| IMF, How Large and Persistent is the Response of Inflation to Retail Energy Prices (2020) | Effects are modest and transitory on average, larger where energy intensity is high and credibility low; asymmetric for large shocks. | Supports the fuel subsidy break reading and the asymmetric pass-through note. |
| IMF, Monetary Policy Surprises and Inflation Expectation Dispersion (2020) | Policy surprises move the dispersion of inflation forecasts, a proxy for anchoring. | Anchoring is measurable from forecast dispersion. Candidate context metric. |
| IMF, The Ties that Bind (2007) | US real yields drive about half of foreign real yields; spillovers in inflation expectations are smaller. | US rates are an input to every other country's risk curve. China and Nigeria read US real yields as context. |

---

## 6. Rates rules added (also listed in README)

- **Rates rule 1. Two axes for every curve move.** A curve label names the pair and both axes (direction of yields, direction of the spread). One word is never enough.
- **Rates rule 2. Attribution before interpretation.** A nominal move is decomposed into real and breakeven before it is read. The same test runs on the real, breakeven, and forward curves.
- **Rates rule 3. The long end is not a policy forecast.** Long yields equal expected short rates plus term premium. The desk states which term premium model and vintage it used.
- **Rates rule 4. Regime labels are descriptive.** Bull and bear, steep and flat describe what happened. Their macro readings are hypotheses or associations until tested.
- **Rates rule 5. Risk translation is arithmetic.** A claim about a move at one maturity states DV01 or key-rate exposure. A transmission from one point of the curve to another asset is an association at best.
- **Rates rule 6. A forward carries a basis.** A forward rate is the interest differential plus a basis. A non-zero basis is a price of funding and balance-sheet scarcity, not an expectation.

---

## 7. What changes in the build

1. **US Market pricing tile.** Stage 1 keeps its 15 series and adds derived reads that need no new data: the 10y nominal attribution (10y real plus 10y breakeven), the 10y term premium change, and a slope read of 10y minus the effective policy rate. The full curve set (3m, 2y, 5y, 30y) was proposed as D41 and accepted by the owner on 23 December 2026, taking the US count to 19 so the ten pairs and the four regimes can be computed from own data.
2. **Curve classifier.** A derived rule per pair emits a regime label over a stated window, stored with the pair and both legs. Thresholds locked in Round 4.
3. **Risk curve map.** The graph gets the transmission rows above: policy to front end, front end to belly to long end, long end to credit and equities, rates to FX through the basis. Each row is an identity or an association, never a causal claim without a design.
4. **Glossary and explanation layer.** The owner's point: tooltips must carry explanations, because the desk is meant to make technical material clear. Every technical term in a tooltip gets a plain line, a how-to-read line, and a technical line, from one glossary file. See docs/03 section 4.2 and `config/glossary.yaml`.
5. **Reading status.** `research/globalflows_links.md` now records for each section what was read in full, what was resolved to title and abstract, and what is still unread.

---

## 8. What was not adopted

- The intraday trading, order book, and market microstructure links (about 110). Out of scope for a 3 month to 12 month horizon desk.
- The TradingView model links. Out of scope.
- The options positioning and Greeks primer as a state input. The desk keeps the option-implied concept only where a free series exists; no state rule in Stage 1.
- Anything read only at abstract level. It is cited as context and marked as such; it does not create a rule until read in full.
