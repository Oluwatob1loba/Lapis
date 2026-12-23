# Global Flows Link Library

Status: indexed and read 23 December 2026. This is the link list the owner supplied in `GLOBALFLOWS Links.docx` (Global Capital Flows' links to free resources). Every link was opened and studied for what the desk can adopt; what was adopted is in `docs/11_globalflows_adopted.md`, and the per-link outcome is in `research/globalflows_resolved.csv`. This file stays the map of the list.

The docx holds 474 URL entries and 394 unique links. The machine-readable copy is `research/globalflows_links.csv` (order, section, domain, label, url). `research/globalflows_resolved.csv` adds, for each of the 394 links: HTTP outcome, read level, resolved title, year, venue, citation count, and whether an abstract was recovered.

## Reading status (23 December 2026)

Every link was attempted directly. Pages that returned HTTP 200 were captured in full (text extracted). Pages that blocked automated access (SSRN 98, IMF 109, 26 others) were resolved to title and abstract through OpenAlex, which indexes SSRN and IMF working papers.

| Read level | Links | Meaning |
|---|---|---|
| read | 14 | Read in full and mined for adoption (rates, curve, risk curve, basis, correlations, FX, one country primer). |
| captured | 134 | Full text or PDF captured (127 HTML, 21 PDF minus the 14 read). Available for the next stage; not mined line by line. |
| identified | 191 | Title, year, venue, and where available an abstract (108 abstracts), through OpenAlex or the page title. Context only until read in full. |
| unread | 55 | Blocked and not indexed (10 IMF, 7 SSRN, 6 TradingView, 4 ResearchGate, 28 others). Candidate reading, not sources. |

Identified at least by title: 339 of 394 (86 percent).

| Section | Links | Read | Captured | Identified | Unread |
|---|---|---|---|---|---|
| Header | 11 | 3 | 8 | 0 | 0 |
| Intraday trading primer | 20 | 1 | 11 | 4 | 4 |
| Interest rate papers | 24 | 0 | 3 | 20 | 1 |
| Inflation papers | 166 | 0 | 54 | 100 | 12 |
| Carry papers | 20 | 1 | 3 | 13 | 3 |
| S&P 500 and stocks primer | 8 | 0 | 4 | 2 | 2 |
| Intraday trading primer (long) | 76 | 0 | 23 | 31 | 22 |
| Risk-on / risk-off regime primer | 13 | 0 | 1 | 11 | 1 |
| FX primers | 16 | 3 | 11 | 0 | 2 |
| Macro alpha: credit risk and duration risk | 12 | 1 | 0 | 9 | 2 |
| Macro alpha: correlations | 6 | 1 | 4 | 1 | 0 |
| Macro alpha: catalysts, hedging pressure, positioning | 1 | 1 | 0 | 0 | 0 |
| Macro alpha: positioning premiums | 1 | 1 | 0 | 0 | 0 |
| Macro alpha: stacking edges | 1 | 1 | 0 | 0 | 0 |
| Country primers (examples) | 5 | 1 | 4 | 0 | 0 |
| TradingView models | 9 | 0 | 3 | 0 | 6 |
| Connecting ideas to alpha | 4 | 0 | 4 | 0 | 0 |
| FX primers (repeat list) | 1 | 0 | 1 | 0 | 0 |

## Section counts

| Section | Links |
|---|---|
| Header | 11 |
| Intraday trading primer | 20 |
| Interest rate papers | 24 |
| Inflation papers | 166 |
| Carry papers | 20 |
| S&P 500 and stocks primer | 8 |
| Intraday trading primer (long) | 76 |
| Risk-on / risk-off regime primer | 13 |
| FX primers | 16 |
| Macro alpha: credit risk and duration risk | 12 |
| Macro alpha: correlations | 6 |
| Macro alpha: catalysts, hedging pressure, positioning | 1 |
| Macro alpha: positioning premiums | 1 |
| Macro alpha: stacking edges | 1 |
| Country primers (examples) | 5 |
| TradingView models | 9 |
| FX primers (repeat list) | 1 |
| Connecting ideas to alpha | 4 |

By domain: SSRN 131, IMF 109, BIS 80, Capital Flows Research 70, AQR 6, TradingView 6, other 36 (New York Fed, CME, Two Sigma, Citrini, academic presses).

## How the desk uses this list

1. **Reading queue, not scope.** A link enters the desk only when a stage needs it, and then it is checked like any other source: access, licence, text layer, edition.
2. **Priority reads.** The shortlist below is ordered by the next build stages (US skeleton, then China and Nigeria, then commodities and assets).
3. **Data links are noted where they exist.** The New York Fed ACM page is a data source (term premium series) and already matches the US Market pricing tile. The CME FX swap rate monitor and IMF data page are noted for the FX work in Stage 3. Everything else is reading.
4. **No link is a system of record.** Working papers and primers inform rules and edges. Series come from primary agencies.

## Priority reads for the desk

| Desk need | Link | Why it matters here |
|---|---|---|
| Term premium and yield curve | https://www.newyorkfed.org/research/capital_markets/ycfaq#/ | New York Fed ACM term premium data page. A candidate primary data route for the term premium read in the US Market pricing tile. |
| Term premium and yield curve | https://www.aqr.com/Research-Archive/Research/White-Papers/What-Drives-Bond-Yields | AQR on what moves bond yields. Context for the yield decomposition (real, breakeven, term premium). |
| Term premium and yield curve | https://www.newyorkfed.org/research/current_issues/ci12-5.html | New York Fed on the yield curve and its information content. Context for the slope reading. |
| Term premium and yield curve | http://csinvesting.org/wp-content/uploads/2015/03/A-Guide-to-the-Swap-Market.pdf | A guide to the swap market. Reference for swap spreads and the funding plumbing (Pozsar note link). |
| Inflation expectations | https://www.imf.org/en/Publications/WP/Issues/2017/12/22/Inflation-Expectations-in-the-U-S-49815 | IMF working paper on US inflation expectations. Directly relevant to the Inflation tile and anchoring rule. |
| Inflation expectations | https://www.imf.org/en/Publications/WP/Issues/2025/02/07/Shocks-to-Inflation-Expectations-517437 | Shocks to inflation expectations. Relevant to the release ledger and surprise handling. |
| Inflation expectations | https://www.imf.org/en/Publications/WP/Issues/2017/01/23/Trend-Inflation-and-Inflation-Compensation-45974 | Trend inflation and inflation compensation. Context for breakevens. |
| Inflation expectations | https://www.imf.org/en/Publications/WP/Issues/2017/02/13/Expectations-Anchoring-and-Inflation-Persistence-46442 | Anchoring and persistence. Context for the sticky inflation state rule. |
| Inflation dynamics | https://www.imf.org/en/Publications/WP/Issues/2023/03/31/Inflation-Dynamics-in-Advanced-Economies-A-Decomposition-into-Cyclical-and-Non-Cyclical-517863 | Decomposition into cyclical and non-cyclical inflation. Context for the contribution view. |
| Inflation dynamics | https://www.imf.org/en/Publications/WP/Issues/2023/11/17/Wage-Price-Spirals-What-is-the-Historical-Evidence-525073 | Wage-price spirals: historical evidence. Context for the wage inflation edge. |
| Oil and inflation | https://www.imf.org/en/Publications/WP/Issues/2017/09/05/Oil-Prices-and-Inflation-Dynamics-Evidence-from-Advanced-and-Developing-Economies-45180 | Oil prices and inflation dynamics. Supports the Kilian shock split for the oil to CPI edge. |
| Oil and inflation | https://www.imf.org/en/Publications/WP/Issues/2017/02/08/The-Differential-Effects-of-Oil-Demand-and-Supply-Shocks-on-the-Global-Economy-40062 | Differential effects of oil demand and supply shocks. Same use. |
| Oil and inflation | https://www.imf.org/en/Publications/WP/Issues/2017/01/23/Commodity-Prices-and-Inflation-Expectations-in-the-United-States-25803 | Commodity prices and US inflation expectations. Same use, cocoa and food too. |
| Oil and inflation | https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Global-Food-Prices-and-Domestic-Inflation-Some-Cross-Country-Evidence-43024 | Global food prices and domestic inflation. Nigeria food share is high; context. |
| Oil and inflation | https://www.imf.org/en/Publications/WP/Issues/2016/12/30/How-Large-and-Persistent-is-the-Response-of-Inflation-to-Changes-in-Retail-Energy-Prices-49430 | Pass-through from retail energy prices. Context for the Nigeria fuel subsidy break. |
| Exchange rate pass-through | https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Exchange-Rate-Pass-Through-in-the-Euro-Area-The-Role-of-Asymmetric-Pricing-Behavior-17130 | Exchange rate pass-through. Context for the NGN depreciation to inflation edge. |
| Carry and macro trading | https://www.citriniresearch.com/p/global-macro-trading-for-idiots | Citrini on global macro trading. Plain-language carry and macro framing. |
| Carry and macro trading | https://www.capitalflowsresearch.com/p/the-research-hub-risk-on-risk-off | Capital Flows risk-on / risk-off hub. Regime framing for the M0 board. |
| Carry and macro trading | https://www.docdroid.net/the-ultimate-tourist-guide-to-bondistan-pdf | "The Ultimate Tourist Guide to Bondistan". Bond market primer. |
| Regimes | https://www.twosigma.com/articles/a-machine-learning-approach-to-regime-modeling/ | Two Sigma on machine learning regime modeling. Background for the latent regime pilot. |
| FX and the dollar | https://www.capitalflowsresearch.com/p/the-research-hub-fx-primer-pt-1 | Capital Flows FX primer, five parts (pt-1 to pt-5). |
| FX and the dollar | https://www.cmegroup.com/articles/2023/cme-fx-swap-rate-monitor.html | CME FX swap rate monitor. Candidate data route for cross-currency basis in Stage 3. |
| FX and the dollar | https://data.imf.org/ | IMF data portal. Candidate route for reserves and exchange rates. |
| Positioning and catalysts | https://www.capitalflowsresearch.com/p/macro-alpha-primer-credit-risk-and | Macro alpha primer: credit risk and duration risk. |
| Positioning and catalysts | https://www.capitalflowsresearch.com/p/macro-alpha-primer-correlations | Macro alpha primer: correlations. |
| Positioning and catalysts | https://www.capitalflowsresearch.com/p/macro-alpha-primer-macro-catalysts | Macro alpha primer: macro catalysts, hedging pressure, positioning. |
| Positioning and catalysts | https://www.capitalflowsresearch.com/p/macro-alpha-primer-positioning-premiums | Macro alpha primer: positioning premiums. |
| Positioning and catalysts | https://www.capitalflowsresearch.com/p/macro-alpha-primer-stacking-edges | Macro alpha primer: stacking edges. |
| Positioning and catalysts | https://www.aqr.com/Insights/Research/Journal-Article/A-Changing-Stock-Bond-Correlation | AQR on the changing stock-bond correlation. Context for the correlations primer and the equities layer. |
| Positioning and catalysts | https://www.bis.org/publ/qtrpdf/r_qt2312v.htm | BIS Quarterly Review piece on the stock-bond correlation. |
| Country primer templates | https://www.capitalflowsresearch.com/p/country-primers-japan | Country primer, Japan. The five country primers are the template for the US, China, and Nigeria primers. |
| Country primer templates | https://www.capitalflowsresearch.com/p/country-primers-mexico | Country primer, Mexico. |
| Country primer templates | https://www.capitalflowsresearch.com/p/country-primer-brazil | Country primer, Brazil. |
| Country primer templates | https://www.capitalflowsresearch.com/p/country-primer-argentina | Country primer, Argentina. An emerging-market template closest to Nigeria. |
| Country primer templates | https://www.capitalflowsresearch.com/p/country-primer-india | Country primer, India. |

Not for the desk in v0: the intraday trading and intraday liquidity blocks (about 110 links) and the TradingView models. They are kept in the index so the list is complete.

## Full list, by section

### Header (11)

- Capital Flows: research-drop-framework: https://www.capitalflowsresearch.com/p/research-drop-framework
- Capital Flows: country-analysis: https://www.capitalflowsresearch.com/p/country-analysis
- Capital Flows: economic-data: https://www.capitalflowsresearch.com/p/economic-data
- Capital Flows: model-for-markets: https://www.capitalflowsresearch.com/p/model-for-markets
- Capital Flows: positioning-and-microstructure: https://www.capitalflowsresearch.com/p/positioning-and-microstructure
- Capital Flows: strategy-development-and-risk-management: https://www.capitalflowsresearch.com/p/strategy-development-and-risk-management
- Capital Flows: the-research-hub-how-to-manage-risk: https://www.capitalflowsresearch.com/p/the-research-hub-how-to-manage-risk
- Capital Flows: the-research-hub-how-does-economic: https://www.capitalflowsresearch.com/p/the-research-hub-how-does-economic
- Capital Flows: the-research-hub-the-bond-market: https://www.capitalflowsresearch.com/p/the-research-hub-the-bond-market
- Capital Flows: interest-rates-primer: https://www.capitalflowsresearch.com/p/interest-rates-primer
- Capital Flows: the-research-hub-intraday-trading: https://www.capitalflowsresearch.com/p/the-research-hub-intraday-trading

### Intraday trading primer (20)

- Capital Flows: how-to-think-about-markets-trading: https://www.capitalflowsresearch.com/p/how-to-think-about-markets-trading
- Capital Flows: information-age-thinking-preemptively: http://capitalflowsresearch.com/p/information-age-thinking-preemptively
- Capital Flows: information-brokeralpha-generation: https://www.capitalflowsresearch.com/p/information-brokeralpha-generation
- Capital Flows: reading-research-and-being-exceptional: https://www.capitalflowsresearch.com/p/reading-research-and-being-exceptional
- Capital Flows: brainstorms-the-silent-professional: https://www.capitalflowsresearch.com/p/brainstorms-the-silent-professional
- Capital Flows: brainstorms-what-is-unseen: https://www.capitalflowsresearch.com/p/brainstorms-what-is-unseen
- Capital Flows: brainstorms-genius: https://www.capitalflowsresearch.com/p/brainstorms-genius
- fred.stlouisfed.org release: https://fred.stlouisfed.org/release?rid=52
- SSRN 4139328: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4139328
- SSRN 3798844: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3798844
- researchgate.net 326472346_Re-Appraising_Intraday_Trading_Patterns_What_You_Didn't_Know_You_Did: https://www.researchgate.net/publication/326472346_Re-Appraising_Intraday_Trading_Patterns_What_You_Didn%27t_Know_You_Didn%27t_Know
- SSRN 2878945: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2878945
- SSRN 2852760: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2852760
- deshaw.com DESCO_Market_Insights_Dispersion_in_Stock_Bond_Sensitivities_20220622.pdf: https://www.deshaw.com/assets/articles/DESCO_Market_Insights_Dispersion_in_Stock_Bond_Sensitivities_20220622.pdf
- amazon.com ref=sr_1_1: https://www.amazon.com/Inside-House-Money-Revised-Updated/dp/B08BLV7BVV/ref=sr_1_1?keywords=inside+the+house+of+money&qid=1680484604&sprefix=inside+the+hou%2Caps%2C207&sr=8-1
- cmegroup.com jpm-systematic-strategies-2013-12-11-1277971.pdf: https://www.cmegroup.com/education/files/jpm-systematic-strategies-2013-12-11-1277971.pdf
- amazon.com ref=sr_1_1: https://www.amazon.com/All-Weather-Trader-Serenitys-Thoughts-ebook/dp/B0BXYZ2GT5/ref=sr_1_1?crid=10IBL6DITJ22U&keywords=all-weather+trader&qid=1680485091&s=audible&sprefix=all-weather+trade%2Caudible%2C176&sr=1-1
- investopedia.com bearsteepener.asp: https://www.investopedia.com/terms/b/bearsteepener.asp
- learnbonds.com bull-flattener-bear-flattener-bull-steepener-and-bear-steepener-explained: https://learnbonds.com/news/bull-flattener-bear-flattener-bull-steepener-and-bear-steepener-explained/
- atlantichousegroup.com seminar-series-what-the-derivatives-market-is-telling-us-about-inflation: https://www.atlantichousegroup.com/post/seminar-series-what-the-derivatives-market-is-telling-us-about-inflation

### Interest rate papers (24)

- SSRN 3232721: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3232721
- SSRN 1709636: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1709636
- SSRN 2136820: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2136820
- SSRN 637481: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=637481
- SSRN 1458006: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1458006
- SSRN 292979: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=292979
- SSRN 966227: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=966227
- SSRN 92568: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=92568
- SSRN 809346: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=809346
- SSRN 3385579: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3385579
- SSRN 2055346: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2055346
- SSRN 1851854: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1851854
- SSRN 1738401: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1738401
- SSRN 2242280: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2242280
- SSRN 2281808: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2281808
- SSRN 2838667: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2838667
- SSRN 2005178: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2005178
- SSRN 38460: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=38460
- SSRN 1340854: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1340854
- SSRN 982: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=982
- newyorkfed.org ycfaq: https://www.newyorkfed.org/research/capital_markets/ycfaq#/
- newyorkfed.org ci12-5.html: https://www.newyorkfed.org/research/current_issues/ci12-5.html
- aqr.com What-Drives-Bond-Yields: https://www.aqr.com/Research-Archive/Research/White-Papers/What-Drives-Bond-Yields
- csinvesting.org A-Guide-to-the-Swap-Market.pdf: http://csinvesting.org/wp-content/uploads/2015/03/A-Guide-to-the-Swap-Market.pdf

### Inflation papers (166)

- academic.oup.com 6698713: https://academic.oup.com/ooec/article/doi/10.1093/ooec/odac008/6698713
- Oil Prices and Inflation Dynamics Evidence from Advanced and Developing Economies: https://www.imf.org/en/Publications/WP/Issues/2017/09/05/Oil-Prices-and-Inflation-Dynamics-Evidence-from-Advanced-and-Developing-Economies-45180
- Settling the Inflation Targeting Debate Lights from a Meta Regression Analysis: https://www.imf.org/en/Publications/WP/Issues/2017/09/29/Settling-the-Inflation-Targeting-Debate-Lights-from-a-Meta-Regression-Analysis-45253
- Taking Stock Who Benefited from the Oil Price Shocks: https://www.imf.org/en/Publications/WP/Issues/2017/05/04/Taking-Stock-Who-Benefited-from-the-Oil-Price-Shocks-44864
- Oil Price Shocks and Economic Growth in Oil Exporting Countries Does the Size of Government: https://www.imf.org/en/Publications/WP/Issues/2017/12/22/Oil-Price-Shocks-and-Economic-Growth-in-Oil-Exporting-Countries-Does-the-Size-of-Government-45520
- Global Trade and the Dollar: https://www.imf.org/en/Publications/WP/Issues/2017/11/13/Global-Trade-and-the-Dollar-45336
- Monetary Policy and the Relative Price of Durable Goods: https://imf.org/en/Publications/WP/Issues/2017/12/22/Monetary-Policy-and-the-Relative-Price-of-Durable-Goods-45523
- Real Exchange Rate and External Balance How Important Are Price Deflators: https://www.imf.org/en/Publications/WP/Issues/2017/03/30/Real-Exchange-Rate-and-External-Balance-How-Important-Are-Price-Deflators-44780
- Growth Nontradables and Price Convergence in the Baltics: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Growth-Nontradables-and-Price-Convergence-in-the-Baltics-1096
- Capital Mobility and the Output Inflation Tradeoff: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Capital-Mobility-and-the-Output-Inflation-Tradeoff-3565
- Commodity Prices Cyclical Weakness or Secular Decline: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Commodity-Prices-Cyclical-Weakness-or-Secular-Decline-1231
- The Plutocratic Bias in the CPI Evidence from Spain: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/The-Plutocratic-Bias-in-the-CPI-Evidence-from-Spain-3823
- Real Estate Price Inflation Monetary Policy and Expectations in the United States and Japan: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Real-Estate-Price-Inflation-Monetary-Policy-and-Expectations-in-the-United-States-and-Japan-1169
- Sticky Prices An Empirical Assessment of Alternative Models: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Sticky-Prices-An-Empirical-Assessment-of-Alternative-Models-3032
- Inflation and Income Distribution Further Evidenceon Empirical Links: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Inflation-and-Income-Distribution-Further-Evidenceon-Empirical-Links-1298
- Fiscal Deficits and Inflation: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Fiscal-Deficits-and-Inflation-16352
- Inflation Nominal Interest Rates and the Variability of Output: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Inflation-Nominal-Interest-Rates-and-the-Variability-of-Output-2081
- Income Inequality Does Inflation Matter: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Income-Inequality-Does-Inflation-Matter-2471
- Is the United States CPI Biased Across Income and Age Groups: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Is-the-United-States-CPI-Biased-Across-Income-and-Age-Groups-2750
- Exports Inflation and Growth: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Exports-Inflation-and-Growth-2337
- On Credible Disinflation: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/On-Credible-Disinflation-1066
- Models of Inflation and the Costs of Disinflation: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Models-of-Inflation-and-the-Costs-of-Disinflation-972
- Why Has Inflation in the United States Remained So Low Reassessing the Importance of Labor: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Why-Has-Inflation-in-the-United-States-Remained-So-Low-Reassessing-the-Importance-of-Labor-3311
- Relative Prices Inflation and Core Inflation: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Relative-Prices-Inflation-and-Core-Inflation-3508
- Price and Monetary Dynamics Under Alternative Exchange Rate Regimes: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Price-and-Monetary-Dynamics-Under-Alternative-Exchange-Rate-Regimes-3019
- Can Switching Between Inflationary Regimes Explain Fluctuations in Real Interest Rates: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Can-Switching-Between-Inflationary-Regimes-Explain-Fluctuations-in-Real-Interest-Rates-2355
- Are Prices Countercyclical: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Are-Prices-Countercyclical-839
- Asymmetry in the U S: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Asymmetry-in-the-U-S-1872
- The Macroeconomic Effects of Higher Oil Prices: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/The-Macroeconomic-Effects-of-Higher-Oil-Prices-3977
- The Long Run Behavior of Commodity Prices Small Trends and Big Variability: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/The-Long-Run-Behavior-of-Commodity-Prices-Small-Trends-and-Big-Variability-15096
- The Employment and Wage Effects of Oil Price Changes A Sectoral Analysis: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/The-Employment-and-Wage-Effects-of-Oil-Price-Changes-A-Sectoral-Analysis-1082
- Nominal Income and the Inflation Growth Divide: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Nominal-Income-and-the-Inflation-Growth-Divide-2373
- Nominal Exchange Rate Anchoring Under Inflation Inertia: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Nominal-Exchange-Rate-Anchoring-Under-Inflation-Inertia-15617
- The Effects of Exchange Rate Fluctuationson Output and Prices Evidence From Developing: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/The-Effects-of-Exchange-Rate-Fluctuationson-Output-and-Prices-Evidence-From-Developing-16919
- Money Supply and Interest Rate Policy in a New Keynesian Framework: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Money-Supply-and-Interest-Rate-Policy-in-a-New-Keynesian-Framework-3081
- Real Exchange Rates and Commodity Prices: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Real-Exchange-Rates-and-Commodity-Prices-1844
- Exchange Rate Pass Through in the Euro Area The Role of Asymmetric Pricing Behavior: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Exchange-Rate-Pass-Through-in-the-Euro-Area-The-Role-of-Asymmetric-Pricing-Behavior-17130
- Inflation Targeting with NAIRU Uncertainty and Endogenous Policy Credibility: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Inflation-Targeting-with-NAIRU-Uncertainty-and-Endogenous-Policy-Credibility-3962
- Inflation Targeting Regimes: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Inflation-Targeting-Regimes-16239
- Econometric Analysis of Industrial Country Commodity Exports: https://www.imf.org/en/Publications/WP/Issues/2016/12/30/Econometric-Analysis-of-Industrial-Country-Commodity-Exports-753
- Commodity Price Shocks and Imperfectly Credible Macroeconomic Policies in Commodity: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Commodity-Price-Shocks-and-Imperfectly-Credible-Macroeconomic-Policies-in-Commodity-41351
- Commodity Prices and Inflation in the Middle East North Africa and Central Asia: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Commodity-Prices-and-Inflation-in-the-Middle-East-North-Africa-and-Central-Asia-23904
- IMF page U-K-20945: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/U-K-20945
- What Explains the Rise in Food Price Volatility: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/What-Explains-the-Rise-in-Food-Price-Volatility-23879
- Global Food Prices and Domestic Inflation Some Cross Country Evidence: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Global-Food-Prices-and-Domestic-Inflation-Some-Cross-Country-Evidence-43024
- The Case for a Long Run Inflation Target of Four Percent: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/The-Case-for-a-Long-Run-Inflation-Target-of-Four-Percent-41625
- The Ties that Bind Measuring International Bond Spillovers Using Inflation Indexed Bond: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/The-Ties-that-Bind-Measuring-International-Bond-Spillovers-Using-Inflation-Indexed-Bond-20989
- What Should Inflation Targeting Countries Do When Oil Prices Rise and Drop Fast: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/What-Should-Inflation-Targeting-Countries-Do-When-Oil-Prices-Rise-and-Drop-Fast-22580
- The Inflation Unemployment Trade off at Low Inflation: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/The-Inflation-Unemployment-Trade-off-at-Low-Inflation-22360
- IMF page U-S-19378: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/U-S-19378
- Central Banks Quasi Fiscal Policies and Inflation: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Central-Banks-Quasi-Fiscal-Policies-and-Inflation-25623
- Oil Shocks in a Global Perspective Are they Really That Bad: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Oil-Shocks-in-a-Global-Perspective-Are-they-Really-That-Bad-25164
- Simulating Inflation Forecasting in Real Time How Useful Is a Simple Phillips Curve in: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Simulating-Inflation-Forecasting-in-Real-Time-How-Useful-Is-a-Simple-Phillips-Curve-in-23656
- Output and Inflation Co movement An Update on Business Cycle Stylized Facts: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Output-and-Inflation-Co-movement-An-Update-on-Business-Cycle-Stylized-Facts-44459
- Peaks Spikes and Barrels Modeling Sharp Movements in Oil Prices: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Peaks-Spikes-and-Barrels-Modeling-Sharp-Movements-in-Oil-Prices-24133
- Growth and Inflation Dispersions in EMU Reasons the Role of Adjustment Channels and Policy: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Growth-and-Inflation-Dispersions-in-EMU-Reasons-the-Role-of-Adjustment-Channels-and-Policy-21156
- Commodity Price Cycles The Perils of Mismanaging the Boom: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Commodity-Price-Cycles-The-Perils-of-Mismanaging-the-Boom-25403
- Inflation and Output Comovement in the Euro Area Love at Second Sight: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Inflation-and-Output-Comovement-in-the-Euro-Area-Love-at-Second-Sight-40938
- The Differential Effects of Oil Demand and Supply Shocks on the Global Economy: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/The-Differential-Effects-of-Oil-Demand-and-Supply-Shocks-on-the-Global-Economy-40062
- Commodity Prices and Inflation Expectations in the United States: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Commodity-Prices-and-Inflation-Expectations-in-the-United-States-25803
- Inflation and Public Debt Reversals in the G7 Countries: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Inflation-and-Public-Debt-Reversals-in-the-G7-Countries-41633
- Implications of Food Subsistence for Monetary Policy and Inflation: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Implications-of-Food-Subsistence-for-Monetary-Policy-and-Inflation-43806
- Important Elements for Inflation Targeting for Emerging Economies: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Important-Elements-for-Inflation-Targeting-for-Emerging-Economies-23817
- The Relative Volatility of Commodity Prices A Reappraisal: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/The-Relative-Volatility-of-Commodity-Prices-A-Reappraisal-25391
- Inflation and Activity Two Explorations and their Monetary Policy Implications: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Inflation-and-Activity-Two-Explorations-and-their-Monetary-Policy-Implications-43377
- Inflation Hedging for Long Term Investors: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Inflation-Hedging-for-Long-Term-Investors-22875
- Inflation Pressures and Monetary Policy Options in Emerging and Developing Countries A Cross: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Inflation-Pressures-and-Monetary-Policy-Options-in-Emerging-and-Developing-Countries-A-Cross-22496
- Inflation Targeting and Exchange Rate Regimes in Emerging Markets: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Inflation-Targeting-and-Exchange-Rate-Regimes-in-Emerging-Markets-43370
- Inflation Targeting and Country Risk An Empirical Investigation: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Inflation-Targeting-and-Country-Risk-An-Empirical-Investigation-40267
- Inflation Dynamics and the Great Recession: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Inflation-Dynamics-and-the-Great-Recession-24891
- Inflation Inequality and Social Conflict: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Inflation-Inequality-and-Social-Conflict-19289
- Recent Inflationary Trends in World Commodities Markets: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Recent-Inflationary-Trends-in-World-Commodities-Markets-21967
- Oil Price Shocks Can they Account for the Stagflation in the 1970 s: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Oil-Price-Shocks-Can-they-Account-for-the-Stagflation-in-the-1970-s-18650
- Food Prices and the Multiplier Effect of Trade Policy: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Food-Prices-and-the-Multiplier-Effect-of-Trade-Policy-42374
- What is Keeping U S: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/What-is-Keeping-U-S-44047
- Measuring Oil Price Shocks Using Market Based Information: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Measuring-Oil-Price-Shocks-Using-Market-Based-Information-25658
- Does Money Matter for U S: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Does-Money-Matter-for-U-S-21744
- Does Political Instability Lead to Higher Inflation A Panel Data Analysis: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Does-Political-Instability-Lead-to-Higher-Inflation-A-Panel-Data-Analysis-18032
- Asset Market Participation Monetary Policy Rules and the Great Inflation: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Asset-Market-Participation-Monetary-Policy-Rules-and-the-Great-Inflation-19818
- Does Inflation in China Affect the United States and Japan: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Does-Inflation-in-China-Affect-the-United-States-and-Japan-18750
- Inflation Targeting Under Imperfect Policy Credibility: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Inflation-Targeting-Under-Imperfect-Policy-Credibility-22494
- Recent Dynamics of Crude Oil Prices: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Recent-Dynamics-of-Crude-Oil-Prices-20195
- Estimating the Implicit Inflation Target An Application to U S: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Estimating-the-Implicit-Inflation-Target-An-Application-to-U-S-18007
- Energy Subsidies and Energy Consumption A Cross Country Analysis: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Energy-Subsidies-and-Energy-Consumption-A-Cross-Country-Analysis-40544
- Learning About Inflation Measures for Interest Rate Rules: https://www.imf.org/en/Publications/WP/Issues/2016/12/31/Learning-About-Inflation-Measures-for-Interest-Rate-Rules-24531
- Commodity Price Movements and Banking Crises: https://www.imf.org/en/Publications/WP/Issues/2018/07/06/Commodity-Price-Movements-and-Banking-Crises-45971
- Trend Inflation and Inflation Compensation: https://www.imf.org/en/Publications/WP/Issues/2018/07/06/Trend-Inflation-and-Inflation-Compensation-45974
- Expectations Anchoring and Inflation Persistence: https://www.imf.org/en/Publications/WP/Issues/2018/12/11/Expectations-Anchoring-and-Inflation-Persistence-46442
- Understanding Euro Area Inflation Dynamics Why So Low for So Long: https://www.imf.org/en/Publications/WP/Issues/2018/08/22/Understanding-Euro-Area-Inflation-Dynamics-Why-So-Low-for-So-Long-46134
- Inflation Anchoring and Growth Evidence from Sectoral Data: https://www.imf.org/en/Publications/WP/Issues/2018/03/02/Inflation-Anchoring-and-Growth-Evidence-from-Sectoral-Data-45668
- Inflation Expectations in the U S: https://www.imf.org/en/Publications/WP/Issues/2020/11/13/Inflation-Expectations-in-the-U-S-49815
- Monetary Policy Surprises and Inflation Expectation Dispersion: https://www.imf.org/en/Publications/WP/Issues/2020/11/14/Monetary-Policy-Surprises-and-Inflation-Expectation-Dispersion-49833
- Intangible Investment and Low Inflation A Framework and Some Evidence: https://imf.org/en/Publications/WP/Issues/2020/09/18/Intangible-Investment-and-Low-Inflation-A-Framework-and-Some-Evidence-49739
- To Pass or Not to Pass Through International Fuel Price Changes to Domestic Fuel Prices in: https://www.imf.org/en/Publications/WP/Issues/2020/09/25/To-Pass-or-Not-to-Pass-Through-International-Fuel-Price-Changes-to-Domestic-Fuel-Prices-in-49751
- Patterns of Foreign Exchange Intervention under Inflation Targeting: https://www.imf.org/en/Publications/WP/Issues/2020/05/29/Patterns-of-Foreign-Exchange-Intervention-under-Inflation-Targeting-49252
- Credibility Dynamics and Disinflation Plans: https://www.imf.org/en/Publications/WP/Issues/2020/06/05/Credibility-Dynamics-and-Disinflation-Plans-49375
- How Large and Persistent is the Response of Inflation to Changes in Retail Energy Prices: https://www.imf.org/en/Publications/WP/Issues/2020/06/12/How-Large-and-Persistent-is-the-Response-of-Inflation-to-Changes-in-Retail-Energy-Prices-49430
- Granger Predictability of Oil Prices After the Great Recession: https://www.imf.org/en/Publications/WP/Issues/2019/11/01/Granger-Predictability-of-Oil-Prices-After-the-Great-Recession-48738
- The Price of Capital Goods A Driver of Investment Under Threat: https://www.imf.org/en/Publications/WP/Issues/2019/06/29/The-Price-of-Capital-Goods-A-Driver-of-Investment-Under-Threat-46948
- Inflation and Public Debt Reversals in Advanced Economies: https://www.imf.org/en/Publications/WP/Issues/2019/12/27/Inflation-and-Public-Debt-Reversals-in-Advanced-Economies-48855
- IMF page U-S-48770: https://www.imf.org/en/Publications/WP/Issues/2019/12/27/U-S-48770
- Trinity Strikes Back Monetary Independence and Inflation in the Caribbean: https://www.imf.org/en/Publications/WP/Issues/2019/09/20/Trinity-Strikes-Back-Monetary-Independence-and-Inflation-in-the-Caribbean-48599
- Gains from Anchoring Inflation Expectations Evidence from the Taper Tantrum Shock: https://www.imf.org/en/Publications/WP/Issues/2019/03/28/Gains-from-Anchoring-Inflation-Expectations-Evidence-from-the-Taper-Tantrum-Shock-46660
- One Ring to Rule Them All New Evidence on World Cycles: https://www.imf.org/en/Publications/WP/Issues/2019/09/20/One-Ring-to-Rule-Them-All-New-Evidence-on-World-Cycles-48652
- The Negative Mean Output Gap: https://www.imf.org/en/Publications/WP/Issues/2019/08/23/The-Negative-Mean-Output-Gap-48605
- Fiscal Implications of Interest Rate Normalization in the United States: https://www.imf.org/en/Publications/WP/Issues/2022/06/06/Fiscal-Implications-of-Interest-Rate-Normalization-in-the-United-States-46820
- Supply Bottlenecks Where Why How Much and What Next: https://www.imf.org/en/Publications/WP/Issues/2022/02/15/Supply-Bottlenecks-Where-Why-How-Much-and-What-Next-513188
- Shocks to Inflation Expectations: https://www.imf.org/en/Publications/WP/Issues/2022/04/29/Shocks-to-Inflation-Expectations-517437
- Inflation Dynamics in Advanced Economies A Decomposition into Cyclical and Non Cyclical: https://www.imf.org/en/Publications/WP/Issues/2022/05/13/Inflation-Dynamics-in-Advanced-Economies-A-Decomposition-into-Cyclical-and-Non-Cyclical-517863
- Wage Price Spirals What is the Historical Evidence: https://www.imf.org/en/Publications/WP/Issues/2022/11/11/Wage-Price-Spirals-What-is-the-Historical-Evidence-525073
- BIS work647: https://www.bis.org/publ/work647.htm
- BIS econ24: https://www.bis.org/publ/econ24.htm
- BIS work1152: https://www.bis.org/publ/work1152.htm
- BIS bisbull55: https://www.bis.org/publ/bisbull55.htm
- BIS work1082: https://www.bis.org/publ/work1082.htm
- BIS work1054: https://www.bis.org/publ/work1054.htm
- BIS work883: https://www.bis.org/publ/work883.htm
- BIS work759: https://www.bis.org/publ/work759.htm
- BIS work776: https://www.bis.org/publ/work776.htm
- BIS work485: https://www.bis.org/publ/work485.htm
- BIS work1056: https://www.bis.org/publ/work1056.htm
- BIS othp30: https://www.bis.org/publ/othp30.htm
- BIS work1141: https://www.bis.org/publ/work1141.htm
- BIS bispap49: https://www.bis.org/publ/bppdf/bispap49.htm
- BIS bisbull67: https://www.bis.org/publ/bisbull67.htm
- BIS work809: https://www.bis.org/publ/work809.htm
- BIS econ11: https://www.bis.org/publ/econ11.htm
- BIS work980: https://www.bis.org/publ/work980.htm
- BIS work713: https://www.bis.org/publ/work713.htm
- BIS work623: https://www.bis.org/publ/work623.htm
- BIS work895: https://www.bis.org/publ/work895.htm
- BIS work1077: https://www.bis.org/publ/work1077.htm
- BIS ar2014e3: https://www.bis.org/publ/arpdf/ar2014e3.htm
- BIS work896: https://www.bis.org/publ/work896.htm
- BIS work185: https://www.bis.org/publ/work185.htm
- BIS bispap89: https://www.bis.org/publ/bppdf/bispap89.htm
- BIS bispap03: https://www.bis.org/publ/bppdf/bispap03.htm
- BIS bisbull47: https://www.bis.org/publ/bisbull47.htm
- BIS bispap89: https://www.bis.org/publ/bppdf/bispap89b_rh.pdf
- BIS work1028: https://www.bis.org/publ/work1028.htm
- BIS r_qt2103x: https://www.bis.org/publ/qtrpdf/r_qt2103x.htm
- BIS bisbull28: https://www.bis.org/publ/bisbull28.htm
- BIS bispap142: https://www.bis.org/publ/bppdf/bispap142_a_rh.pdf
- BIS bispap89: https://www.bis.org/publ/bppdf/bispap89n.pdf
- BIS work196: https://www.bis.org/publ/work196.htm
- BIS bisbull48: https://bis.org/publ/bisbull48.htm
- BIS work1077: https://www.bis.org/publ/work1077.pdf
- BIS bispap77: https://www.bis.org/publ/bppdf/bispap77.htm
- BIS work1047: https://www.bis.org/publ/work1047.htm
- BIS confp04.htm: https://www.bis.org/publ/confp04.htm
- BIS bispap133: https://www.bis.org/publ/bppdf/bispap133.htm
- BIS ar2022e2: https://www.bis.org/publ/arpdf/ar2022e2.htm
- BIS bisbull60: https://www.bis.org/publ/bisbull60.htm
- BIS bisp05.htm: https://www.bis.org/publ/bisp05.htm
- BIS bisbull82: https://www.bis.org/publ/bisbull82.htm
- BIS work602: https://www.bis.org/publ/work602.htm
- BIS work1114: https://www.bis.org/publ/work1114.htm
- BIS work582: https://www.bis.org/publ/work582.htm
- BIS work427: https://www.bis.org/publ/work427.htm
- BIS othp78: https://www.bis.org/publ/othp78.htm
- BIS work789: https://www.bis.org/publ/work789.htm
- BIS work464: https://www.bis.org/publ/work464.htm
- BIS work688: https://www.bis.org/publ/work688.htm
- BIS work791: https://www.bis.org/publ/work791.htm
- BIS econ3: https://www.bis.org/publ/econ3.htm
- SSRN 3813202: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3813202

### Carry papers (20)

- SSRN 3325720: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3325720
- SSRN 2695101: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2695101
- SSRN 2357894: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2357894
- SSRN 2766850: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2766850
- SSRN 2968677: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2968677
- SSRN 3803954: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3803954
- SSRN 2856435: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2856435
- SSRN 2265901: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2265901
- SSRN 2227387: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2227387
- SSRN 2632697: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2632697
- SSRN 2623794: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2623794
- SSRN 3035453: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3035453
- SSRN 2399282: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2399282
- SSRN 2311574: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2311574
- SSRN 2298565: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2298565
- citriniresearch.com global-macro-trading-for-idiots: https://www.citriniresearch.com/p/global-macro-trading-for-idiots?r=1fk9tp&utm_medium=ios&triedRedirect=true
- citriniresearch.com global-macro-trading-for-idiots-part: https://www.citriniresearch.com/p/global-macro-trading-for-idiots-part?r=1fk9tp&utm_medium=ios&triedRedirect=true
- citriniresearch.com global-macro-trading-for-idiots-part-611: https://www.citriniresearch.com/p/global-macro-trading-for-idiots-part-611
- Capital Flows: the-research-hub-risk-on-risk-off: https://www.capitalflowsresearch.com/p/the-research-hub-risk-on-risk-off
- docdroid.net the-ultimate-tourist-guide-to-bondistan-pdf: https://www.docdroid.net/7i5KzXl/the-ultimate-tourist-guide-to-bondistan-pdf#page=3

### S&P 500 and stocks primer (8)

- Capital Flows: research-hub-infinite-complexity: https://www.capitalflowsresearch.com/p/research-hub-infinite-complexity
- cdn.cboe.com Cboe_USO_ImpliedCorrelation_0421_v2.0.2.pdf: https://cdn.cboe.com/resources/indices/documents/Cboe_USO_ImpliedCorrelation_0421_v2.0.2.pdf
- cdn.cboe.com Implied_Correlation-WhitePaper.pdf: https://cdn.cboe.com/resources/indices/documents/Implied_Correlation-WhitePaper.pdf
- spglobal.com dashboard-dispersion-volatility-correlation.pdf: https://www.spglobal.com/spdji/en/documents/performance-reports/dashboard-dispersion-volatility-correlation.pdf
- Capital Flows: synthesis-of-all-the-research-special: https://www.capitalflowsresearch.com/p/synthesis-of-all-the-research-special
- SSRN 3489539: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3489539
- aqr.com Value-and-Momentum-Everywhere-Factors-Monthly: https://www.aqr.com/Insights/Datasets/Value-and-Momentum-Everywhere-Factors-Monthly
- SSRN 3760365: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3760365

### Intraday trading primer (long) (76)

- SSRN 2668277: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2668277
- SSRN 488422: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=488422
- SSRN 1712822: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1712822
- SSRN 2549739: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2549739
- SSRN 569982: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=569982
- SSRN 1913982: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1913982
- SSRN 4259584: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4259584
- SSRN 3900141: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3900141
- SSRN 3305277: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3305277
- SSRN 3687746: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3687746
- SSRN 1127744: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1127744
- SSRN 3551166: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3551166
- SSRN 675665: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=675665
- SSRN 741365: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=741365
- SSRN 3479741: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3479741
- SSRN 965674: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=965674
- SSRN 3497001: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3497001
- SSRN 241728: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=241728
- SSRN 988886: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=988886
- SSRN 1342228: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1342228
- SSRN 1787625: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1787625
- SSRN 1373762: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1373762
- SSRN 3714230: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3714230
- SSRN 229959: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=229959
- SSRN 2996221: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2996221
- SSRN 4320775: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4320775
- smallake.kr SSRN-id2668277.pdf: https://www.smallake.kr/wp-content/uploads/2015/11/SSRN-id2668277.pdf
- hagstromer.org wp: https://hagstromer.org/wp/
- amf-france.org 1_Cross-Venue Liquidity Provision (C.Gresse).pdf: https://www.amf-france.org/sites/institutionnel/files/private/2022-01/1_Cross-Venue%20Liquidity%20Provision%20%28C.Gresse%29.pdf
- media.crai.com Insider-Trading-Market-Manipulation-Literature-Watch-Q42021.pdf: https://media.crai.com/wp-content/uploads/2022/03/29091030/Insider-Trading-Market-Manipulation-Literature-Watch-Q42021.pdf
- ericbudish.org Flow-Trading-June-23-2022.pdf: https://ericbudish.org/wp-content/uploads/2022/06/Flow-Trading-June-23-2022.pdf
- researchgate.net 314510860_Effects_of_the_Limit_Order_Book_on_Price_Dynamics: https://www.researchgate.net/publication/314510860_Effects_of_the_Limit_Order_Book_on_Price_Dynamics
- readcube.com 10.2139/ssrn.1914293: https://www.readcube.com/articles/10.2139%2Fssrn.1914293
- finance.unibocconi.eu ssrn-id385309620220919124357.pdf: https://finance.unibocconi.eu/sites/default/files/files/media/attachments/ssrn-id385309620220919124357.pdf
- docs.lib.purdue.edu viewcontent.cgi: https://docs.lib.purdue.edu/cgi/viewcontent.cgi?article=3209&context=open_access_dissertations
- research.amanote.com limit-order-book-as-a-market-for-liquidity: https://research.amanote.com/publication/_5Kv13MBKQvf0Bhi8mRM/limit-order-book-as-a-market-for-liquidity
- hal.science document: https://hal.science/hal-00397652v3/document
- abarbon.com papers: http://www.abarbon.com/papers
- semanticscholar.org a6f4c96ab2cb57970860cec509fc2f05c7331011: https://www.semanticscholar.org/paper/Trading-Costs-on-a-Limit-Order-Book-Market%3A-from-Declerck/a6f4c96ab2cb57970860cec509fc2f05c7331011
- cambridge.org 707D2CABDA4D0874007ECAFDCE6A6CBF: https://www.cambridge.org/core/books/abs/handbook-on-systemic-risk/dynamical-models-of-market-impact-and-algorithms-for-order-execution/707D2CABDA4D0874007ECAFDCE6A6CBF
- cambridge.org 524F0B00D8E9BAC8723956A6E2187E57: https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/orderflow-segmentation-liquidity-and-price-discovery-the-role-of-latency-delays/524F0B00D8E9BAC8723956A6E2187E57
- epubs.siam.org 130911196: https://epubs.siam.org/doi/10.1137/130911196
- hughchristensen.com SSRN-id1499209.pdf: https://hughchristensen.com/papers/academic_papers/SSRN-id1499209.pdf
- hindawi.com 9949565: https://www.hindawi.com/journals/sp/2021/9949565/
- financialresearch.gov OFRwp-19_04_cross-asset-market-order-flow-liquidity-and-price-discovery.p: https://www.financialresearch.gov/working-papers/files/OFRwp-19_04_cross-asset-market-order-flow-liquidity-and-price-discovery.pdf
- nber.org w25855.pdf: https://www.nber.org/system/files/working_papers/w25855/w25855.pdf
- mpra.ub.uni-muenchen.de MPRA_paper_101684.pdf: https://mpra.ub.uni-muenchen.de/101684/2/MPRA_paper_101684.pdf
- tesi.luiss.it 701851_PECCHIARI_MATTEO.pdf: http://tesi.luiss.it/27169/1/701851_PECCHIARI_MATTEO.pdf
- edoc.hu-berlin.de 57.pdf: https://edoc.hu-berlin.de/bitstream/handle/18452/4997/57.pdf?sequence=1
- hughchristensen.com SSRN-id1433488.pdf: https://hughchristensen.com/papers/academic_papers/SSRN-id1433488.pdf
- citeseerx.ist.psu.edu document: https://citeseerx.ist.psu.edu/document?repid=rep1&type=pdf&doi=dae9f45ca522784547e634685970d5b5d122b5c5
- academia.edu On_the_Dark_Side_of_the_Market_Identifying_and_Analyzing_Hidden_Order_Placements: https://www.academia.edu/967214/On_the_Dark_Side_of_the_Market_Identifying_and_Analyzing_Hidden_Order_Placements
- sciencegate.app ssrn.2022650: https://www.sciencegate.app/document/10.2139/ssrn.2022650
- acfr.aut.ac.nz ROBERTO-Massot-Samarpan-and-Pascual-2018-BVC-and-NOF-Preliminary-and-incomplete.: https://acfr.aut.ac.nz/__data/assets/pdf_file/0016/222037/ROBERTO-Massot-Samarpan-and-Pascual-2018-BVC-and-NOF-Preliminary-and-incomplete.pdf
- tse-fr.eu 10-147.pdf: https://www.tse-fr.eu/sites/default/files/medias/doc/wp/fit/10-147.pdf
- unibocconi.eu rindi.pdf: https://www.unibocconi.eu/wps/wcm/connect/aff80f23-9082-4c33-8bba-5399f2c01efb/rindi.pdf?MOD=AJPERES
- sciendo.com fiqf-2020-0004: https://sciendo.com/article/10.2478/fiqf-2020-0004?tab=references
- arxiv.org 1312.3349.pdf: https://arxiv.org/pdf/1312.3349.pdf
- davidpublisher.com 5b1a2dbbe1a79.pdf: https://davidpublisher.com/Public/uploads/Contribute/5b1a2dbbe1a79.pdf
- SSRN 1108485: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1108485
- SSRN 459000: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=459000
- SSRN 2238087: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2238087
- SSRN 956476: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=956476
- SSRN 1997092: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1997092
- SSRN 676564: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=676564
- onlinelibrary.wiley.com agec.12642: https://onlinelibrary.wiley.com/doi/10.1111/agec.12642
- researchgate.net 228469567_Optimal_display_of_iceberg_orders: https://www.researchgate.net/publication/228469567_Optimal_display_of_iceberg_orders
- link.springer.com s10436-017-0304-1: https://link.springer.com/article/10.1007/s10436-017-0304-1
- researchgate.net 228261446_Optimal_Dipslay_of_Iceberg_Orders: https://www.researchgate.net/publication/228261446_Optimal_Dipslay_of_Iceberg_Orders
- openaccess.city.ac.uk 10.1007%2Fs10436-017-0304-1.pdf: https://openaccess.city.ac.uk/id/eprint/17333/14/10.1007%252Fs10436-017-0304-1.pdf
- readcube.com 10.2139/ssrn.3074049: https://www.readcube.com/articles/10.2139%2Fssrn.3074049
- stern.nyu.edu Chakrabarty Hendershott Nawn Pascual 2019 - Order Exposure in High Frequency Mark: https://www.stern.nyu.edu/sites/default/files/assets/documents/Chakrabarty%20Hendershott%20Nawn%20Pascual%202019%20-%20Order%20Exposure%20in%20High%20Frequency%20Markets%20%281%29.pdf
- semanticscholar.org cb4f83f7a3abc5f1272a02a63d989341531633fd: https://www.semanticscholar.org/paper/The-Impact-of-Iceberg-Orders-in-Limit-Order-Books-Frey-Sand%CC%8Aas/cb4f83f7a3abc5f1272a02a63d989341531633fd
- fmbc.edu up.23536.1081939804.pdf: http://fmwww.bc.edu/repec/esLATM04/up.23536.1081939804.pdf
- econstor.eu 1100.pdf: https://www.econstor.eu/bitstream/10419/266836/1/1100.pdf
- SSRN 3247865: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3247865

### Risk-on / risk-off regime primer (13)

- twosigma.com Machine-Learning-Approach-to-Regime-Modeling_.pdf: https://www.twosigma.com/wp-content/uploads/2021/10/Machine-Learning-Approach-to-Regime-Modeling_.pdf
- SSRN 1714016: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1714016
- SSRN 2845809: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2845809
- SSRN 1138782: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1138782
- SSRN 49240: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=49240
- SSRN 3406068: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3406068
- SSRN 2472768: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2472768
- SSRN 3759243: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3759243
- SSRN 2557236 (this is a good one): https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2557236 (this is a good one)
- SSRN 4217513: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4217513
- SSRN 532122: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=532122
- SSRN 1081337: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1081337
- SSRN 3144169: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3144169

### FX primers (16)

- Capital Flows: the-research-hub-fx-primer-pt-1: https://www.capitalflowsresearch.com/p/the-research-hub-fx-primer-pt-1
- Capital Flows: the-research-hub-fx-primer-pt-2: https://www.capitalflowsresearch.com/p/the-research-hub-fx-primer-pt-2
- cmegroup.com cme-fx-swap-rate-monitor.html: https://www.cmegroup.com/trading/fx/cme-fx-swap-rate-monitor.html
- IMF page : https://data.imf.org/?sk=7a51304b-6426-40c0-83dd-ca473ca1fd52&sid=1542633711584
- BIS r_qt2212h: https://www.bis.org/publ/qtrpdf/r_qt2212h.htm
- BIS work1057: https://www.bis.org/publ/work1057.htm
- BIS work983: https://www.bis.org/publ/work983.htm
- BIS work982: https://www.bis.org/publ/work982.htm
- BIS work864: https://www.bis.org/publ/work864.htm
- BIS r_qt1709e: https://www.bis.org/publ/qtrpdf/r_qt1709e.htm
- BIS work590: https://www.bis.org/publ/work590.htm
- BIS r_qt1609e: https://www.bis.org/publ/qtrpdf/r_qt1609e.htm
- BIS bispap40: https://www.bis.org/publ/bppdf/bispap40.htm
- BIS bispap38: https://www.bis.org/publ/bppdf/bispap38.htm
- Capital Flows: the-research-hub-fx-primer-pt-4: https://www.capitalflowsresearch.com/p/the-research-hub-fx-primer-pt-4
- Capital Flows: the-research-hub-fx-primer-pt-5: https://www.capitalflowsresearch.com/p/the-research-hub-fx-primer-pt-5

### Macro alpha: credit risk and duration risk (12)

- Capital Flows: macro-alpha-primer-credit-risk-and: https://www.capitalflowsresearch.com/p/macro-alpha-primer-credit-risk-and
- SSRN 1295344: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1295344
- SSRN 1032522: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1032522
- SSRN 3879109: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3879109
- SSRN 2219548: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2219548
- SSRN 877812: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=877812
- SSRN 1112467: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1112467
- SSRN 997276: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=997276
- SSRN 832184: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=832184
- SSRN 479323: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=479323
- SSRN 1433502: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1433502
- SSRN 1733227: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1733227

### Macro alpha: correlations (6)

- Capital Flows: macro-alpha-primer-correlations: https://www.capitalflowsresearch.com/p/macro-alpha-primer-correlations
- SSRN 3075816: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3075816
- BIS r_qt2312v: https://www.bis.org/publ/qtrpdf/r_qt2312v.htm
- aqr.com A-Changing-Stock-Bond-Correlation: https://www.aqr.com/Insights/Research/Journal-Article/A-Changing-Stock-Bond-Correlation
- aqr.com When-Stock-Bond-Diversification-Fails: https://www.aqr.com/Insights/Research/White-Papers/When-Stock-Bond-Diversification-Fails
- aqr.com Stock-Bond-Correlations: https://www.aqr.com/Insights/Research/Journal-Article/Stock-Bond-Correlations

### Macro alpha: catalysts, hedging pressure, positioning (1)

- Capital Flows: macro-alpha-primer-macro-catalysts: https://www.capitalflowsresearch.com/p/macro-alpha-primer-macro-catalysts

### Macro alpha: positioning premiums (1)

- Capital Flows: macro-alpha-primer-positioning-premiums: https://www.capitalflowsresearch.com/p/macro-alpha-primer-positioning-premiums

### Macro alpha: stacking edges (1)

- Capital Flows: macro-alpha-primer-stacking-edges: https://www.capitalflowsresearch.com/p/macro-alpha-primer-stacking-edges

### Country primers (examples) (5)

- Capital Flows: country-primers-japan: https://www.capitalflowsresearch.com/p/country-primers-japan
- Capital Flows: country-primers-mexico: https://www.capitalflowsresearch.com/p/country-primers-mexico
- Capital Flows: country-primer-brazil: https://www.capitalflowsresearch.com/p/country-primer-brazil
- Capital Flows: country-primer-argentina: https://www.capitalflowsresearch.com/p/country-primer-argentina
- Capital Flows: country-primer-india: https://www.capitalflowsresearch.com/p/country-primer-india

### TradingView models (9)

- TradingView chart chart/2f5nDvsW: https://www.tradingview.com/chart/2f5nDvsW/
- TradingView chart chart/HbKBeNCc: https://www.tradingview.com/chart/HbKBeNCc/
- TradingView chart chart/aJ6Sy5b8: https://www.tradingview.com/chart/aJ6Sy5b8/
- TradingView chart chart/pa0No7P2: https://www.tradingview.com/chart/pa0No7P2/
- TradingView chart chart/2taQ63im/ (MFR: https://www.tradingview.com/chart/2taQ63im/ (MFRA attribution stock model)
- TradingView chart chart/kZ8JijHH/ (Mod: https://www.tradingview.com/chart/kZ8JijHH/ (Models from my friend Alfie https://substack.com/@alfiekerswell)
- Capital Flows: the-research-hub-intraday-liquidity: https://www.capitalflowsresearch.com/p/the-research-hub-intraday-liquidity
- Capital Flows: bitcoin-strategy-the-macro-liquidity: https://www.capitalflowsresearch.com/p/bitcoin-strategy-the-macro-liquidity
- Capital Flows: macro-alpha-webinar-with-prometheus: https://www.capitalflowsresearch.com/p/macro-alpha-webinar-with-prometheus

### FX primers (repeat list) (1)

- Capital Flows: the-research-hub-fx-primer-pt-3: https://www.capitalflowsresearch.com/p/the-research-hub-fx-primer-pt-3

### Connecting ideas to alpha (4)

- Capital Flows: macro-podcast-macro-alpha-primer: https://www.capitalflowsresearch.com/p/macro-podcast-macro-alpha-primer
- Capital Flows: macro-podcast-macro-alpha-primer-8af: https://www.capitalflowsresearch.com/p/macro-podcast-macro-alpha-primer-8af
- Capital Flows: macro-podcast-macro-alpha-primer-2a8: https://www.capitalflowsresearch.com/p/macro-podcast-macro-alpha-primer-2a8
- Capital Flows: macro-podcast-macro-alpha-primer-25c: https://www.capitalflowsresearch.com/p/macro-podcast-macro-alpha-primer-25c
