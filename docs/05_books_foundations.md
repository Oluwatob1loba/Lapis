# Book Foundations

Status: notes from the three books supplied on 22 December 2026, extended the same day with six method sources and nineteen domain sources plus three official URLs. These are foundations, not the research frontier. The desk will need primary data and further reading beyond them. Build rules that follow from the method sources are in docs/09; build rules that follow from the domain sources are in docs/10.

---

## 1. Olivier Blanchard, Macroeconomics, 9th edition (Pearson, 2025)

The core macro reference. The book is organised as a core (short run, medium run, long run) plus extensions (expectations, open economy, policy). The chapter map below links each chapter to the desk's state dimensions.

| Chapters | Content | Desk use |
|---|---|---|
| 1-2 | A tour of the world and the book. GDP, unemployment, inflation, Okun's law, Phillips curve, short/medium/long run. | Defines the three headline variables and the time horizons. |
| 3 | The goods market. Composition of GDP, demand for goods, equilibrium output, investment equals saving. | S1 growth; GDP expenditure identity. |
| 4 | Financial markets I. Money demand and supply, interest rate determination, central bank money, liquidity trap. | S4 and S5; policy rate and liquidity. |
| 5 | Goods and financial markets: IS-LM. | Links real economy and rates. |
| 6 | Financial markets II: extended IS-LM. Nominal vs real interest rates, risk and risk premia, financial intermediaries, leverage, financial shocks. | Real rate identity; risk premium; S7. |
| 7 | The labour market. Wage and price setting, natural rate of unemployment. | S2 slack; wage inflation. |
| 8 | Phillips curve, natural rate, inflation. Expectations, supply shocks. | S3 inflation dynamics and expectations. |
| 9 | From short to medium run: IS-LM-PC. | Connects demand, inflation, and policy. |
| 10-13 | Growth. Facts, saving, capital accumulation, technological progress, challenges. | Long-run context; China growth; not a short-run state input. |
| 14 | Financial markets and expectations. Present values, bond prices and yields, yield curve, stock prices as present values, risk and bubbles. | S8 valuation; bond math; equity price = PV of expected payouts. |
| 15 | Expectations, consumption, and investment. | Transmission from expectations to spending and capex. |
| 16 | Expectations, output, and policy. | Policy credibility and expectations. |
| 17 | Openness in goods and financial markets. Balance of payments, interest parity. | S6 external; BoP identity. |
| 18 | The goods market in an open economy. Trade balance, Marshall-Lerner, depreciation. | Nigeria FX and trade channel. |
| 19 | Output, the interest rate, and the exchange rate. | Open-economy policy transmission. |
| 20 | Exchange rate regimes. Pegs, crises, flexible rates, common currency areas. | Nigeria managed FX; China managed float. |
| 21 | Should policymakers be restrained? Uncertainty, expectations, credibility, politics. | Policy rules and limits. |
| 22 | Fiscal policy: summing up. Government budget constraint, debt arithmetic, debt-to-GDP evolution, Ricardian equivalence, dangers of high debt. | S4 fiscal; debt dynamics. |
| 23 | Monetary policy: summing up. Inflation targeting, interest rate rules, unconventional policy, financial stability. | S4 monetary; policy reaction function. |
| 24 | Epilogue: history of macro thought. | Background only. |

Key relations to anchor:

- **Real interest rate (exact):** 1 + r = (1 + i) / (1 + expected inflation). Approximation: r ≈ i - expected inflation. Chapter 6.
- **Debt-to-GDP dynamics:** the ratio rises or falls depending on the interest rate versus the growth rate, and on the primary balance. Chapter 22. The desk should show r - g and the primary balance, not the debt level alone.
- **Balance of payments:** the current account and the financial account mirror each other; reserves are the buffer. Chapter 17.
- **Bond price as present value; yield curve interpretation.** Chapter 14.
- **Stock price as present value of expected payouts.** Chapter 14. This is the bridge to equity valuation.
- **Okun's law and the Phillips curve.** Chapter 2, 8. Output, unemployment, and inflation are linked, not independent tiles.
- **IS-LM-PC.** Chapter 9. A compact map of demand, inflation, and policy.

Caveats:

- The book is a textbook, not a trading model. It gives identities and mechanisms, not thresholds or edges for the desk.
- It is written mainly for advanced economies. Nigeria's FX scarcity, fiscal dominance, and imported inflation need additional sources.
- China's credit and property mechanics are not covered in depth. Need separate reading.

---

## 2. The Cartoon Introduction to Economics, Volume One: Microeconomics (Bauman and Klein, 2010)

Scope: introductory microeconomics in graphic form. Scarcity, opportunity cost, supply and demand, elasticity, market structures, competition, monopoly, externalities, and market failure.

Desk use:

- Micro foundations for equities. Pricing power, margins, competition, and incentives are the bridge from macro to a single stock.
- Useful as an intuition refresher, not as a technical reference.

Note: the supplied PDF is image-based and the local PDF tool has no OCR engine, so its text was not extracted. Image-only sources are deferred until OCR is available. No desk rule relies on this book.

---

## 3. The Cartoon Introduction to Economics, Volume Two: Macroeconomics (Bauman and Klein, 2010-2012)

Scope: introductory macro in graphic form. GDP, inflation, unemployment, money, fiscal and monetary policy, trade, and growth.

Desk use:

- Intuition layer for the core concepts before Blanchard's formal treatment.
- Not a source of definitions for the desk. Definitions come from primary sources and the textbooks.

Note: also image-based, same OCR limitation. Deferred with the other image-only sources until OCR is available.

---

## 4. Method sources (added 22 December 2026)

These were supplied after the first three books, on Claude's recommendation, with one instruction from the owner: do these first, they change how you build. The build rules are in docs/09. This section is the reading map.

| Source | What it gives the desk | Where it lands |
|---|---|---|
| Hernan and Robins, Causal Inference: What If (2025 online edition) | Exchangeability, positivity, consistency; causal diagrams, colliders, backdoor criterion; selection bias; target trial emulation; time-varying treatments | Edge types: identity, causal, association, hypothesis. Claim card for every causal edge. Acyclic time-unrolled graph. Selection nodes. No post-treatment controls. |
| Hamilton, Time Series Analysis (1994), ch 13 and ch 22 | Kalman filter; Markov chains; mixtures; time series models with changes in regime | State kind `latent`; filtered versus smoothed probabilities; real-time re-estimation; one growth regime pilot. |
| Kim and Nelson, State-Space Models with Regime Switching (1999), ch 3 to 7 | State-space models, Markov switching, Kim filter, smoothing, heteroskedastic disturbances, Gibbs sampling | Same as Hamilton, with the estimation and filtering details for the pilot. |
| Hyndman and Athanasopoulos, Forecasting: Principles and Practice | Four simple benchmarks; accuracy measures; rolling-origin evaluation; residual diagnostics; prediction intervals; STL; ETS; ARIMA; VAR | Benchmarks first; 80% and 95% intervals on every forecast; rolling-origin evaluation at 3, 6, and 12 months; decomposition is descriptive. |
| Lopez de Prado, Advances in Financial Machine Learning (2018), ch 7, 11, 12 | Purging and embargo; backtest overfitting and selection bias; record every trial; walk-forward versus CPCV | `rule_trial` log; frozen thresholds; purge and embargo by the outcome horizon; vintage walk-forward as default; CPCV at Stage 6. |
| Croushore and Stark, real-time data papers (JoE 2001; WP 99-4; WP 01-10; WP 02-3) | Vintages; revision types; real-time versus latest-available data; forecast evaluation with real-time data | Vintage-first replay; RTDSM backfill for covered US series; revision class per series; revision sensitivity shown; own vintages elsewhere. |

Extraction note: the Hernan and Robins, Hyndman, Lopez de Prado, and Croushore and Stark PDFs have text layers. The Hamilton and Kim and Nelson PDFs are image-only scans. Owner decision, 23 December 2026: image-only sources are deferred until OCR is available. Their contents pages were read as images; no passage is quoted, and no rule or number in docs/09 relies on them. The pilot design cites them by chapter only until they are processed.

---

## 5. Domain sources (added 22 December 2026)

The rest of Claude's reading list, supplied after the method batch. These are domain references: they tell the desk what to look at inside each country, commodity, and asset class. The build rules are in docs/10. This section is the reading map.

| Source | What it gives the desk | Where it lands |
|---|---|---|
| Naughton, The Chinese Economy (2007; 2nd ed 2018) | China's macro policy instruments, total social financing and shadow banking, LGFVs and land finance, fiscal boundaries, the 1994 reform | China credit and fiscal tiles; augmented deficit; saving-investment reading |
| Pettis, The Great Rebalancing (2013) | China is investment-driven; the trade surplus is a residual of savings above investment; financial repression; the exorbitant burden | China external tile; the saving-investment identity; the US-China edge stays a hypothesis |
| Biggs, Mayer and Pick (2010) | Credit impulse: the change in the flow of credit, not the stock | Exact credit impulse definition; stock versus flow in the US and Nigeria too |
| Ilmanen, Expected Returns (2011) | Carry and value indicators; total return equals carry plus capital gains; forwards are break-even, not expectations; cyclical variation of risk premia | Break-even rule; carry and value reads; Market pricing tile |
| Pozsar, Global Money Notes | Money market plumbing: TGA and RRP swap reserves for bills | Net liquidity is an identity; its effect is an association at best |
| Eichengreen, Exorbitant Privilege (2011) | The dollar's role erodes slowly; a dollar crash is a tail driven by US mismanagement | Dollar crash scenario; reserve status edge stays a hypothesis |
| Reinhart and Rogoff, This Time Is Different (2009) | Serial default; debt intolerance; Nigeria's five defaults since 1960 | Nigeria stress thresholds; "this time is different" as a rule |
| Obstfeld and Rogoff (1996) | Sovereign risk; exclusion from markets; prior defaults raise later borrowing costs | Nigeria external constraint prior |
| Geman, Commodities and Commodity Derivatives (2005) | Convenience yield, storage theory, curve shape, inventory and volatility | Oil and cocoa curve and inventory mechanics |
| Kilian, three oil papers (2008, 2009, 2010) | Oil price shocks are three shocks: supply, global demand, precautionary demand; effects differ; volatility origins; stagflation depends on the monetary regime | Oil shock mix reading; oil edges split by shock type |
| Damodaran, Investment Valuation (2012) | Currency-consistent risk-free rate; country risk premium and double counting; normalised earnings; peer-group multiples | US and NGX valuation reads; double-counting validation |
| Burniske and Tatar, Cryptoassets (2017) | Equation of exchange, velocity, discounting, NVT, "garbage in, garbage out" | Crypto valuation as scenario; NVT as a context metric |
| Narayanan et al., Bitcoin and Cryptocurrency Technologies (2016) | Supply schedule, halving, difficulty adjustment, mining economics | Supply rules as identities; mining cost is not a floor |
| BIS Annual Economic Report 2026; BIS WP 1363; BIS Papers 170 | Stablecoins as money-like instruments; 98 percent dollar-denominated; bank lending versus fiscal space channels; three adoption scenarios | Stablecoins as a separate crypto class and a Nigeria FX context series; named tail scenarios |
| World Bank Nigeria Development Update (page) | Biannual review of Nigeria's reforms, outlook, and structural issues | Nigeria review source; latest 8 October 2026 |
| CBN Monetary Policy Communiques (page) | Dated policy rate decisions and corridor, about six a year | Nigeria policy rate primary source |
| ICCO Quarterly Bulletin of Cocoa Statistics (page) | Production, grindings, stocks, prices in SDR and USD, London and New York futures, from 1960, quarterly | Cocoa primary source |

Extraction note: all nineteen PDFs have text layers except Obstfeld and Rogoff, which is an image-only scan. It is deferred until OCR is available (owner decision, 23 December 2026): cited by chapter only, no passage quoted, no rule relies on it. The three URLs were checked live on 22 December 2026.

Added 23 December 2026: the owner sent a journal PDF, the Global Flows link list, and the NBS GDP rebasing PDF. The link list (394 unique links) is indexed in `research/globalflows_links.md` as a candidate pool; the two PDFs were not found at their supplied paths and are pending. Every source the owner has shared, from the method batch onward, is listed with its status in `research/corpus_index.md`. The corpus is the standing reference library: each stage's rules cite back to it, and data tables inside the documents are used as cross-checks and fallbacks with page citations, never as a silent replacement for a primary series.

---

## 6. What the books do not cover

- Nigeria-specific macro and FX mechanics.
- China's credit impulse, property cycle, and local government finance.
- Crypto fundamentals and market structure.
- Market microstructure and delivery mechanics.
- Statistical visualization and provenance.

Covered by the method sources above: causal inference, regime estimation, forecast evaluation, backtest hygiene, and real-time data revisions. Covered by the domain sources: China's credit and fiscal mechanics, the dollar and external constraints, Nigeria's reform and break history, commodity storage and oil shocks, valuation, and crypto and stablecoins. Gaps that remain are filled by primary data, official publications, and the R&D notes in this folder. Still not supplied: a Hamilton oil-shock paper, a joint Kilian and Hamilton paper, and a dedicated nowcasting text beyond the Giannone, Reichlin and Small paper cited in docs/10 section 8.1.
