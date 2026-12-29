# Domain Foundations: What the Second Batch Changes

Status: adopted 22 December 2026, addendum 23 December 2026. The owner supplied the domain sources on 22 December 2026: 19 PDFs and 3 official URLs. Docs/09 recorded the method sources. This document records the domain sources: China, the United States and the dollar, Nigeria and emerging-market external constraints, commodities, equities, and crypto. It amends docs 01, 02, 04, 05, 07 and 08, and adds to Round 4. No code exists yet, so every change is a design change.

Addendum 23 December 2026: the owner sent three more items (a journal PDF, the Global Flows link list, and the NBS GDP rebasing PDF). All three have now been read. The NBS rebasing report is absorbed in section 4 below (figures verified against the release). The Giannone, Reichlin and Small nowcasting paper was read in full; section 8.1 carries its notes. The Global Flows link list was opened link by link and mined for adoption in `docs/11_globalflows_adopted.md`; per-link outcomes are in `research/globalflows_resolved.csv`. Image-only sources are deferred until OCR is available. Open items were resolved or given a default in section 11. Every source the owner has shared now sits in one list: `research/corpus_index.md`.

Short version: the domain sources do not change the scope, the sequence, or the stack. They change what the desk reads inside each country and asset class, and they add three missing rules: an explicit promotion test for edges, a structural break register for Nigeria, and a release ledger for real-time reads.

---

## 0. Sources and extraction status

| # | Source | File | What it is | Text extracted |
|---|---|---|---|---|
| 1 | Naughton, The Chinese Economy: Transitions and Growth (2007) | `The Chinese Economy_ Transitions and Growth{Naughton B.}(2007)...pdf` | Transition-era China economics | Yes. 545 pages. Read contents, ch 4.6.2, ch 18 headings. |
| 2 | Naughton, The Chinese Economy: Adaptation and Growth (2nd ed, 2018) | `Chinese Economy - Adaptation and Growth{Barry Naughton}(2018...)...pdf` | Current China economics, macro, finance, fiscal | Yes. 609 pages. Read ch 18.3.3, ch 19.6.2, ch 20.6. |
| 3 | Pettis, The Great Rebalancing (2013) | `The Great Rebalancing...{Michael Pettis}(2013...)...pdf` | China's unbalanced growth, the exorbitant burden | Yes. 257 pages. Read ch 4 pp.69-86, ch 8 pp.153-154. |
| 4 | Ilmanen, Expected Returns (2011) | `Expected Returns...{Antti Ilmanen}(2011...)...pdf` | Risk premia, carry, value, cyclical variation | Yes. 594 pages. Read ch 2 pp.33-34, ch 21.1, ch 22.2, ch 26.1. |
| 5 | Biggs, Mayer and Pick, Credit and Economic Recovery: Demystifying Phoenix Miracles (15 March 2010) | `sie1515.pdf` | Credit impulse, stock versus flow | Yes. 25 pages. Read whole paper. |
| 6 | Reinhart and Rogoff, This Time Is Different (2009) | `This Time Is Different...{Carmen M. Reinhart...}(2009...)...pdf` | Crisis history, serial default, debt intolerance | Yes. 512 pages. Read ch 1, ch 4, ch 6. |
| 7 | Obstfeld and Rogoff, Foundations of International Macroeconomics (1996) | `Foundations of International Macroeconomics...{91202379}...pdf` | International macro, sovereign risk | No. Image-only scan, 814 pages. Contents pages read as images. Ch 6 p.349, p.378; ch 8 p.513; ch 9 p.605. |
| 8 | Eichengreen, Exorbitant Privilege (2011) | `Exorbitant Privilege...{Barry Eichengreen}(2011...)...pdf` | Rise and prospects of the dollar | Yes. 222 pages. Read ch 1 pp.8-9, ch 7 pp.154-170. |
| 9 | Pozsar, Global Money Notes #1 to #31 (Credit Suisse, 2013 to 2016) | `global-money-notes-1-31.pdf` | Money market plumbing, reserves, RRP, TGA | Yes. 607 pages. Read note 1 and note 4 pp.2-4. |
| 10 | Geman, Commodities and Commodity Derivatives (2005) | `Commodities and Commodity Derivatives...{Helyette Geman}(2005...)...pdf` | Storage theory, convenience yield, forward curves | Yes. 419 pages. Read ch 2 pp.24-25 and p.38, ch 7 contents. |
| 11 | Kilian, Not All Oil Price Shocks Are Alike (workshop version 2008; published AER 2009) | `kilian.notalloilprices.paper.pdf` | Three oil shocks, structural decomposition | Yes. 29 pages. Read abstract, introduction, conclusion. |
| 12 | Kilian, Oil Price Shocks, Monetary Policy and Stagflation | `kilian.pdf` | Oil, monetary policy, stagflation | Yes. 25 pages. Read pp.60-62. |
| 13 | Kilian, Oil Price Volatility: Origins and Effects (WTO ERSD-2010-02, January 2010) | `ersd201002_e.pdf` | Origins and effects of oil volatility | Yes. 34 pages. Read executive summary pp.2-4. |
| 14 | Damodaran, Investment Valuation, 3rd ed (2012) | `Investment Valuation...{Aswath Damodaran}(2012...)...pdf` | Valuation, risk premiums, earnings, multiples | Yes. 993 pages. Read ch 7 pp.168-170 and implied ERP, ch 9 normalisation, ch 17-18 contents. |
| 15 | Burniske and Tatar, Cryptoassets (2017) | `Cryptoassets...{Chris Burniske...}(2017...)...pdf` | Crypto valuation framework | Yes. 368 pages. Read pp.108-110, 177-180, 204-205. |
| 16 | Narayanan et al., Bitcoin and Cryptocurrency Technologies (draft, 9 February 2016) | `princeton_bitcoin_book.pdf` | Crypto mechanics, mining, consensus | Yes. 308 pages. Read ch 1-2 excerpts and mining sections. |
| 17 | BIS Annual Economic Report 2026 (June 2026) | `aer-2026.pdf` | Macro backdrop, public debt, stablecoins | Yes. 133 pages. Read overview pp.4-5, ch III pp.100-105. |
| 18 | BIS Working Paper 1363, The Macroeconomics of Stablecoins (June 2026) | `working-paper-1363-macroeconomics-stablecoins.pdf` | Stablecoin macro model | Yes. 48 pages. Read abstract and introduction. |
| 19 | BIS Papers 170, The Impact of Stablecoins on the International Monetary and Financial System (May 2026) | `paper-170-impact-stablecoins-international-monetary-and-financial-system.pdf` | Stablecoins and dollarisation | Yes. 33 pages. Read abstract and pp.2-4. |
| 20 | World Bank, Nigeria Development Update (page) | `https://www.worldbank.org/en/country/nigeria/publication/nigeria-development-update-ndu` | Biannual Nigeria report | Live page, 22 December 2026. |
| 21 | Central Bank of Nigeria, Monetary Policy Communiques (page) | `https://www.cbn.gov.ng/documents/mpc.html` | MPC communiques | Live page, 22 December 2026. |
| 22 | ICCO, Quarterly Bulletin of Cocoa Statistics (page) | `https://www.icco.org/icco-documentation/quarterly-bulletin-of-cocoa-statistics/` | Cocoa data, quarterly | Live page, 22 December 2026. Terms verified from the 2026 order form on 23 December 2026. |
| 23 | Nairarates.ng (FX aggregator) | `https://nairarates.ng/` | Naira CBN and black market rate lead | Checked live 23 December 2026. Not adopted: no terms, no methodology, no API, stale to 12 July 2026. |

Notes:

- The reading list said "Kilian and Hamilton papers on oil shocks". The batch contains three Kilian papers. No joint Kilian and Hamilton paper was found, so this is treated as a list error, not a gap. Nothing here depends on one.
- Naughton 2018 supersedes Naughton 2007 for China's macro, financial, and fiscal structure. The 2007 book is used only for the 1994 reform history and the transition period.
- Obstfeld and Rogoff has no text layer. Image-only sources are deferred until OCR is available (section 11). It is cited by chapter only, no passage is quoted, and no desk rule relies on it.
- The BIS 2026 documents are current-affairs and policy analysis. They inform scenarios and context. They are not method sources and they age quickly. Refresh them at the point of use.
- The three URLs were checked live on 22 December 2026. The CBN page listed meetings 304 (24 February 2026) to 308 (23-24 November 2026), and on 23 December 2026 it still listed 2026 only. The ICCO page did not state whether the bulletin is free or by subscription, on either check.
- The NBS home page and the Statistician-General's message were checked live on 22 December 2026. They state that the rebasing of GDP and the CPI was completed in 2025, and the CPI now uses a base period of 2024 = 100. The revised GDP level and base year (2019) come from secondary reports and are flagged for verification in section 11.
- The Global Flows link list (supplied 23 December 2026) holds 394 unique links. It is indexed in `research/globalflows_links.md`, not adopted as sources. A link becomes a source only when a stage needs it and it passes the usual access and licence checks.

---

## 1. The short version

Nine changes:

1. **Edges climb a ladder with tests.** `hypothesis` to `association` to `causal`. Each rung has a written test. Edges can be demoted. Failed tests stay in the trial log. This is the explicit upgrade test recorded in the method review.
2. **China: credit is a flow, not a stock.** The credit impulse is defined exactly. The credit tile shows the composition of total social financing. The external balance is read through saving minus investment.
3. **Nigeria has a structural break register.** The June 2023 FX unification, the 2023 fuel subsidy removal, and the 2025 GDP and CPI rebasing are recorded breaks. Nigeria rules are scored only on the post-break sample. Short windows are labelled provisional.
4. **Release reads carry a ragged edge.** Every state read lists which series are observed through which date. Every release records the first value and the surprise. No nowcasting model is built in v0.
5. **Break-even is not a forecast.** Forward curves, FX forwards, and yield curves are break-even prices. Uncovered interest parity and the pure expectations hypothesis are hypotheses, not identities.
6. **Oil is three shocks, not one price.** Supply, global aggregate demand, and oil-specific precautionary demand have different effects. Oil edges to growth and inflation are split by shock type. Cocoa uses the same storage logic and the ICCO quarterly source.
7. **Valuation is currency-consistent.** Risk-free rate in the same currency as the cash flows. No country risk premium on top of a yield that already contains default risk. Normalised earnings. Multiples only within peer groups. Crypto valuation is a scenario tool, not a target price.
8. **Stablecoins are a Nigeria FX channel and a separate crypto class.** Dollar stablecoins are a leakage indicator for the naira and a named tail scenario. They are not a state input in Stage 1.
9. **Stage 1 does not grow.** Still 15 series, five tiles, rules first (D41 later accepted four curve series: 19). China, Nigeria, commodities, equities, and crypto changes land in their own stages or in existing tiles.

What is not changing: scope, sequence, stack, the five-tile cap, neutral labels, no signals, FRED and ALFRED policy, the method layer in docs/09.

---

## 2. China: credit as a flow, and the saving-investment identity

### What the sources say, in plain English

- **Biggs, Mayer and Pick (2010).** A credit-less recovery, a "Phoenix Miracle", appears credit-less only because GDP is compared with the stock of credit. Spending is financed by new borrowing, a flow. The change in the flow of credit, scaled by GDP, is the credit impulse (p.3; eq. 6, p.7). The flow can turn up while the stock is still falling. In US data from 1954Q4 to 2008Q4 (217 quarters, 19 recovery quarters), the impulse is positive and significant in recoveries while credit growth is not (Table 1, p.16). The authors say explicitly that they do not identify the direction of causality between credit and output (p.4). Nigeria appears in their data appendix as one of 22 systemic sudden stop episodes, the 1984 episode (p.19).
- **Pettis (2013).** China is an investment-driven economy, not an export-driven one. The trade surplus is a residual: policies push the savings rate above the investment rate (pp.69-70). The current account is identically savings minus investment. Financial repression transfers roughly 3 to 8 percent of GDP a year from households to borrowers, plus about 1 percent from the deposit-lending spread, a hidden tax of 4 to 9 percent of GDP (p.85). The renminbi was undervalued by an estimated 15 to 30 percent, which works as a consumption tax on imports and a subsidy to exporters (p.84). In "The Exorbitant Burden", he argues that foreign accumulation of dollars forces Americans to consume beyond their means, rather than the other way round (pp.153-154).
- **Naughton (2018).** China has three policy instruments: monetary, fiscal, and exchange-rate policy. Monetary policy carries most of the burden. The fiscal accounts have vague boundaries: social security funds and a budget adjustment fund sit outside the headline, and policy banks such as the China Development Bank carry out fiscal-like spending on their balance sheets (pp.460-461). "Total social credit" is the PBC term for all flows from the financial to the non-financial sector. Shadow banking surged in 2010 to 2012 after the stimulus, as funds escaped the repressed banking system (p.504). Local government financing vehicles (LGFVs) doubled their debt from 4.5 to 9 trillion RMB between end-2007 and 2009, over 80 percent from banks. The National Audit Office found 10.89 trillion RMB of direct local debt, 2.7 trillion guaranteed, and 4.3 trillion contingent at June 2013: direct debt at 18.5 percent of GDP, all three at 30 percent (pp.533-534). About half of LGFVs hoped to repay through land sales. In 2015 and 2016, 8 trillion RMB of local debt, more than 10 percent of GDP, was converted into local bonds, mostly placed on bank balance sheets.
- **Naughton (2007).** The 1994 fiscal reform created a 17 percent VAT, broadened the tax base, and raised the central share of collected taxes, with rules for sharing revenue with provinces (p.103). This is the origin of the local government incentive to rely on land finance.

### What changes in the build

**1. The credit impulse gets one exact definition.** For a credit stock `C` (nominal, end of month) and nominal GDP `Y` (four-quarter sum):

`credit_impulse_t = ( (C_t - C_{t-12}) - (C_{t-12} - C_{t-24}) ) / Y_{t-12}`

This is the change in the 12-month flow of credit, divided by GDP: the second difference of the stock, scaled. The desk stores it as a derived series with the formula in the definition graph. It is an identity, not an estimate. Stock growth is still shown for context, but it is not a state input.

**2. The China credit tile shows composition.** Total social financing is split into bank loans, shadow credit (trust and entrusted loans, undiscounted banker's acceptances), and government bonds. The same total with a different mix means different things: a loan-funded impulse, a bond-funded impulse, and a shadow-funded impulse have different risk and different persistence. The tile shows the impulse and the shares together.

**3. The external balance is read through saving minus investment.** Current account equals saving minus investment. The China external tile shows the saving-investment balance and the split of any change: is the surplus falling because investment fell or because saving fell (consumption rose)? A surplus that shrinks because investment collapsed is not a rebalancing. This is an identity plus a reading rule, not a model.

**4. The fiscal stance uses an augmented deficit.** Because of off-budget funds and policy bank lending, the headline deficit understates the stance. The China fiscal series uses an augmented deficit where the components are available, and lists what is included.

**5. Graph labels for China edges.** The credit impulse to domestic demand edge is `association` at best: the paper is explicit that it does not identify causality. Reserve accumulation to US yields is `hypothesis`: Pettis and Eichengreen disagree on the mechanism and the sign of the effect (section 3). Property to credit is `hypothesis` until a design exists.

---

## 3. The United States, the dollar, and external constraints

### What the sources say, in plain English

- **Ilmanen (2011).** Expected returns are time-varying, and historical averages can mislead. Forward-looking indicators such as value and carry are better proxies than extrapolation of past returns (pp.33-34). Carry is the return earned if market conditions stay unchanged: the yield differential for FX, yield income for bonds, dividend yield for equities, and the roll effect for commodity futures (pp.421-422). Total return equals carry plus capital gains. That is an identity. A forward rate is a break-even, not an expectation: it equals the market's expected future rate only if the risk premium is zero. Uncovered interest parity and the pure expectations hypothesis are hypotheses, and both have failed empirically (p.421). Value indicators have pitfalls: operating versus reported earnings, one-year trailing versus ten-year smoothed earnings, yield to maturity assumptions, option-adjusted spreads, financing costs, and quotation conventions (pp.410-412). Ex ante risk premia are countercyclical: they fall through expansions and rise fast in contractions, and curve steepness is the indicator best timed to the business cycle (pp.457-461).
- **Pozsar, Global Money Notes.** The Fed's overnight reverse repo facility and the Treasury General Account are the plumbing behind the net liquidity measure. A rise in the TGA funded by bill issuance drains reserves from the banking system and supplies bills to cash pools; reverse repo does the same for money funds (note 4, pp.2-4). The note describes the accounting, not a causal effect on asset prices.
- **Pettis versus Eichengreen.** Pettis argues that the reserve role imposes a burden: foreign accumulation of dollars forces the US to consume beyond its means and distorts its economy (pp.153-154). Eichengreen argues the privilege is real, that the dollar's role is likely to erode slowly into a multi-currency world, and that a dollar crash is a tail event that would be brought on by US mismanagement, not by foreign selling (pp.8-9; ch 7, pp.154-170).
- **Reinhart and Rogoff (2009).** Serial default is the norm for many emerging markets, not the exception. Debt intolerance is the duress emerging markets feel at debt levels that advanced countries treat as manageable; safe thresholds depend on a country's own history of default and inflation (pp.69-70). Crisis definitions use quantitative thresholds, for example an inflation crisis at 20 percent a year over the full sample (ch 1). "This time is different" is the most expensive sentence in finance.
- **Obstfeld and Rogoff (1996).** Sovereign risk in international capital markets: a country's access to world insurance markets can be withdrawn after default, and prior defaults affect the terms of later borrowing (ch 6, p.349; p.378). Flexible-price and sticky-price open-economy models (ch 8, p.513; ch 9, p.605) are the reference for exchange-rate regimes and credibility.

### What changes in the build

**1. Carry and value reads are added where the desk already has the data.** On the US Market pricing tile, the desk shows the earnings yield (E/P) or its absence explicitly, real yields, and credit spreads where available. Each read is labelled as a forward-looking proxy with its pitfall. No new series are added to the Stage 1 list for this.

**2. Forward curves are labelled break-even.** The 10-year yield, the breakeven series, and any forward curve are shown as prices, not as the market's expected path. The desk never writes "the market expects" from a forward curve. Where the desk discusses the expected path, it says what risk premium assumption would be needed.

**3. Net liquidity is an identity.** Net liquidity equals Fed total assets minus ON RRP minus the TGA. That formula is an identity. The claim that net liquidity drives risk assets is an `association` at best, and it needs a trial row. The plumbing notes explain why the components move together; they do not make the claim causal.

**4. Reserve status to US borrowing costs stays a hypothesis.** Two credible sources disagree on the mechanism and the sign. The edge is `hypothesis`, with both authors cited. It does not become `association` because a chart looks convincing.

**5. Default history is a prior for Nigeria, not a current-state input.** Nigeria has defaulted five times since independence in 1960, more often than any other country over the same period (Reinhart and Rogoff, p.92). Prior defaults raise later borrowing costs (Obstfeld and Rogoff, p.378). The Nigeria stress thresholds for reserves and spreads are set lower than for a country with a clean record. The prior is written in the rule, not hidden.

**6. Named tail scenario: dollar crash.** Trigger is US fiscal or monetary mismanagement, not foreign selling (Eichengreen). The scenario is listed in the scenario register with its trigger and its transmission channel into the naira and into Nigeria's external buffers.

---

## 4. Nigeria and emerging-market external constraints

### What the sources say, in plain English

- **Reinhart and Rogoff (2009).** Nigeria has defaulted five times since 1960, more than any other country in the same period (p.92). Debt intolerance means default can come at debt levels well below the 60 percent Maastricht line (pp.69-70).
- **The 2023 reforms.** The CBN's own reforms page describes the 2023 change to a willing buyer, willing seller model for trade transactions, eliminating multiple exchange-rate windows. The World Bank's June 2023 Nigeria Development Update describes the petrol subsidy elimination and the FX reforms, and the December 2023 edition describes the move to a unified, transparent, flexible exchange rate. The NDU is biannual. The latest edition is dated 8 October 2026; earlier editions include April 2026, October 2025, May 2025, October 2024, December 2023, and June 2023.
- **The 2025 rebasing, verified from the NBS release.** The NBS "Rebasing of Gross Domestic Product" report (15 pages) confirms the new base year 2019 (from 2010) and covers 2019 to 2023, built on a supply and use table with 46 industries and 217 products. Nominal GDP at market prices: 2019 N205.09tn, 2020 N213.64tn, 2021 N243.30tn, 2022 N274.23tn, 2023 N314.02tn, 2024 N372.82tn. The new level is above the old base by 41.7 percent (2019), 39.0 (2020), 38.7 (2021), 36.1 (2022), 34.6 (2023), 35.4 (2024). Real growth on the new base: -6.96 percent (2020), 0.95 (2021), 4.32 (2022), 3.04 (2023), 3.38 (2024). The 2019 shares moved: agriculture 22.12 to 25.83 percent, industry 27.65 to 21.08, services 50.22 to 53.09. The five largest 2019 activities are crop production 17.58, trade 17.42, real estate 10.78, telecoms 6.78, and crude petroleum and natural gas 5.85 percent; real estate displaced oil to fifth place (old base: crude 8.60, real estate 6.24). Some activities were revised enormously: water transport +1,367 percent, arts and entertainment +303, transport services +243, administrative and support +3,366, human health +233, forestry +843, livestock +458. FISIM was reallocated; the informal sector is 42.5 percent of GDP (old 41.4). The annex carries 46-activity tables at current and constant prices. The earlier secondary reports (372.8 trillion, 35.4 percent, services 53) match the release. The CPI rebasing (base period 2024 = 100) is a separate NBS operation. The NBS home page showed November 2026 inflation at 13.92 percent, core 11.49 percent, food 17.94 percent.
- **CBN MPC.** Communiques are published for each meeting. The page listed the 304th meeting (24 February 2026) through the 308th (23-24 November 2026). That is roughly six meetings a year. Each communique gives the policy rate decision and the corridor.
- **BIS Papers 170 (May 2026).** About 98 percent of stablecoin value is dollar-denominated, so stablecoins initially reinforce existing currency hierarchies. Private store-of-value and medium-of-exchange functions face the most immediate pressure in emerging markets with high inflation or exchange-rate volatility. Stablecoin flows are associated with subsequent domestic currency depreciation, deviations from covered interest parity, and wedges between stablecoin-implied and official exchange rates in segmented markets. Three scenarios: niche adoption, digital dollarisation, and domestic stablecoin integration. Digital dollarisation is the tail: rapid currency substitution that erodes monetary sovereignty.

### What changes in the build

**1. A structural break register.** New config directory `config/breaks/<break_id>.yaml`, one file per known break. First entries, all Nigeria:

| break_id | Date | Series affected | What changes |
|---|---|---|---|
| `NG_FX_UNIFICATION_2023` | June 2023 | Official FX rate, FX spread, FX turnover | Multiple windows collapsed into one willing-buyer, willing-seller market. The level of the official rate and the official-parallel spread are not comparable across the date. |
| `NG_FUEL_SUBSIDY_2023` | May 2023 | Pump prices, CPI transport and energy, fiscal subsidy | Administered price jumped. Inflation process changes. |
| `NG_GDP_REBASE_2025` | 2025 | Real and nominal GDP, sector shares, GDP deflator | New base year. Levels and shares change. Growth rates across the rebasing are not comparable without a backcast. |
| `NG_CPI_REBASE_2025` | 2025 | CPI headline, core, food, weights | New base period 2024 = 100. Year-on-year inflation around the transition is not comparable. |

**2. Series carry their breaks.** `series.breaks` lists the ids of the breaks that touch the series. The definition graph links each break to the series it affects.

**3. Nigeria rules are scored only on the post-break sample.** Any state rule or historical claim for a Nigeria series uses data after the latest break that touches it. Percentiles, z-scores, and thresholds are computed on the post-break sample only. Pre-break history is shown in grey as a different regime, with the break marked. Pooling across a break requires a break test and is recorded as a trial.

**4. Short windows are provisional.** A Nigeria state rule is scored only when it has at least 24 monthly observations after its latest break. Below that, the state is labelled `provisional`, and the record says how many months are available. Post-June-2023 gives about 42 months to December 2026. Post-2025 rebasing gives far less. Many Nigeria states will be provisional for a while. That is honest and it is shown.

**5. Default history sets the prior.** The stress thresholds for reserves, import cover, and Eurobond spreads are set with Nigeria's five defaults in mind. The prior is written into the rule version.

**6. Stablecoin leakage is a context series.** The Nigeria FX tile gains a context series: dollar stablecoin supply and, where measurable, the peer-to-peer naira premium over the official rate. It is not a state input in Stage 1. It is labelled with source and caution.

**7. Source calendar.** NDU is biannual and is a review source, not a monthly input. MPC communiques are the dated primary source for the policy rate, about six a year. ICCO is quarterly.

---

## 5. Commodities: oil and cocoa

### What the sources say, in plain English

- **Geman (2005).** The theory of storage explains the gap between spot and futures prices through the benefit of holding the physical commodity. The convenience yield is that benefit minus the cost of storage; it can be positive or negative and varies with inventory (pp.24-25). The forward curve is `F = S * exp((r - y)(T - t))`; when `r + c < y` the curve is backwardated, when `r - y` is positive it is in contango (p.38). Three implications: volatility is inversely related to stocks; price and volatility are positively correlated for commodities (the "inverse leverage effect"); and forward volatility falls with maturity (the Samuelson effect). Cocoa is traded on the New York and London softs exchanges; the book covers agricultural markets in ch 7 and the oil market in ch 9.
- **Kilian (2008, 2009, 2010).** Oil price changes are not alike. Three structural shocks: shocks to the physical supply of crude, shocks to global aggregate demand for industrial commodities, and oil-specific demand shocks that capture precautionary demand about future supply shortfalls. Supply shocks have small, transitory effects on the price. Precautionary demand shocks have immediate, persistent, large effects. Aggregate demand shocks have a delayed but sustained effect. Historically, price surges were driven mainly by global demand and precautionary demand, not supply disruptions (abstract, pp.1-3). The effects of higher oil prices on US GDP and CPI depend on which shock caused them, which is why regressions of macro aggregates on the oil price alone are unstable. Volatility origins: flow supply shocks have little impact on the real price since 1973; flow demand and speculative demand shocks matter, and the 2003 to 2008 surge was driven by global demand, not speculation (WTO paper, executive summary pp.2-4). Monetary policy and stagflation: whether oil shocks cause stagflation depends on the monetary regime; with a credible commitment to price stability, pass-through to the price level does not become sustained inflation (pp.60-62).
- **ICCO Quarterly Bulletin.** Published in February, May, August, and November. Data from 1960. Contains world production and grindings by region and country, stocks, ICCO composite prices in SDRs and US dollars, London and New York futures prices, and trade in beans, products, and chocolate. The page did not state whether it is free or by subscription.

### What changes in the build

**1. Oil gets a shock mix, not a price.** The oil module reports which of the three Kilian shocks has been driving the price, as a literature-based reading, not a desk estimate. The reading is `association` or `hypothesis`, with the source cited.

**2. Oil edges are split by shock type.** There is no single edge "oil price to US CPI" or "oil price to US growth". There are three edges, one per shock, each labelled `association` or `hypothesis`. A supply shock and a demand shock have opposite signs on growth. Averaging them is what makes the relationship look unstable.

**3. The oil tile shows curve, inventories, and volatility.** Curve shape is read through convenience yield versus financing and storage cost. Inventories and volatility move inversely. Volatility falls with maturity. The tile shows the curve and the inventory series next to each other.

**4. Cocoa uses the same storage logic.** Cocoa is storable. The cocoa tile shows the futures curve, ICCO stocks and grindings, arrivals, and prices. The primary quarterly source is the ICCO Bulletin; the World Bank Pink Sheet is the monthly fallback already verified.

**5. The shock mix is a reading, not a forecast.** It says what has been driving the price. It does not say what the price will do.

---

## 6. Equities and valuation

### What the sources say, in plain English

- **Damodaran (2012).** The risk-free rate must be in the same currency as the cash flows: dollars with US Treasuries, naira with FGN bonds (ch 7). The country risk premium can be estimated from default spreads and relative volatility, or from the spread of a country's dollar bond over Treasuries. Never count the same risk twice: if the discount rate already uses a local bond yield that contains default risk, do not add a country risk premium on top, and do not also haircut cash flows (ch 7, pp.168-170). The implied equity risk premium solves for the required return that equates the index level to expected dividends and buybacks plus growth (ch 7). Earnings must be normalised: for cyclical firms, average over the cycle; separate extraordinary and non-recurring items (ch 9). Multiples are relative valuation and are only meaningful within a peer group; an average multiple can be moved a lot by one or two outliers (ch 17-18).

### What changes in the build

**1. Valuation reads are currency-consistent.** US equity valuation uses USD cash flows and the US Treasury curve. NGX valuation uses NGN cash flows and the FGN curve. A USD-denominated valuation of a Nigerian company uses USD cash flows and the US curve, not the naira curve.

**2. The double-counting check is a validation rule.** If the discount rate uses a naira bond yield, the country risk premium is not added again. The check is written into the valuation read, not left to the analyst.

**3. Earnings are normalised and reported.** Use reported earnings, not operating earnings, where available. For cyclicals, use a multi-year average. Flag negative-earnings firms instead of dropping them silently from an index multiple.

**4. Multiples are peer-group only.** NGX P/E and dividend yield are shown against sector peers and against the market, with the outlier sensitivity stated. The desk does not rank stocks on a single multiple.

**5. No target prices.** Valuation reads are context for the macro state, not buy or sell signals.

---

## 7. Crypto and stablecoins

### What the sources say, in plain English

- **Burniske and Tatar (2017).** Cryptoassets are a new asset class: capital assets, consumable or transformable assets, and store-of-value assets (pp.108-110). A valuation framework uses the equation of exchange: the value of the network equals the value of transactions it must settle divided by velocity, then discounted to today (pp.177-180). The authors are explicit that the inputs are assumptions, that the discount rate for cryptoassets is often 30 percent or more, and that the method is "garbage in, garbage out". They propose a "crypto P/E": network value divided by daily transaction volume, with the caveat that the equilibrium ratio is unknown (pp.204-205).
- **Narayanan et al. (2016).** Bitcoin's supply schedule is a rule: a block reward that halves periodically, a difficulty adjustment that targets a fixed block interval, and a mining economics where hardware and electricity are costs. Mining cost is not a floor for the price. The book is a technical reference for what the network does, not a valuation model.
- **BIS Annual Economic Report 2026 (ch III).** Stablecoins have emerged as money-like instruments on public permissionless blockchains. Today's arrangements have shortcomings: value can fluctuate from the peg, blockchains are fragmented, and unhosted wallets raise integrity concerns. Macro-financial effects depend on adoption, design, and regulation. In economies with weak fundamentals, high demand for foreign stablecoins could foster dollarisation. The report's scenarios for reserve assets and dollarisation, and its Box E on deposit dollarisation, are the reference.
- **BIS Working Paper 1363 (June 2026).** A quantitative model of stablecoins with two opposing channels: a bank lending channel (stablecoin demand raises deposit rates and bank funding costs, reducing loan supply) and a fiscal space channel (issuer demand for Treasury bills lowers sovereign borrowing costs). Calibrated to the US, widespread adoption modestly reduces long-run output, with a positive short-run effect during the transition, and strengthens monetary policy transmission.
- **BIS Papers 170 (May 2026).** About 98 percent of stablecoin value is dollar-denominated. Stablecoins most likely affect private store-of-value and medium-of-exchange roles in economies with macroeconomic instability. Three scenarios: niche adoption, digital dollarisation, and domestic stablecoin integration. Digital dollarisation poses acute risks to monetary sovereignty in emerging markets through rapid currency substitution.

### What changes in the build

**1. The crypto layer keeps C1 to C8 and adds one metric.** Network value to transaction volume (NVT) joins C3 as a valuation-context metric. It is shown with its caveat: the equilibrium ratio is unknown, and the denominator is noisy.

**2. Crypto valuation is a scenario, not a target.** The equation-of-exchange method is available as a research view with every assumption shown: market size, share, velocity, discount rate, and supply at the horizon. It never produces a target price on the board.

**3. Stablecoins are a separate class in the registry.** The registry has a stablecoin type with its own required fields: reserves and their quality, peg history, redemption terms, issuer risk, and jurisdiction. A stablecoin is not judged by the same checklist as a smart-contract platform.

**4. The stablecoin scenarios are named tails.** Niche adoption, digital dollarisation, and domestic stablecoin integration are listed in the scenario register. For Nigeria, digital dollarisation is the relevant tail, with the trigger being a loss of confidence in the naira or in the CBN's ability to defend it.

**5. Supply rules are identities.** The Bitcoin halving schedule and the difficulty adjustment are rules, not forecasts. The desk stores them as identities and shows the next scheduled change.

---

## 8. The three gaps in the source review

### 8.1 Nowcasting: the release ledger and the ragged edge

**The source.** Giannone, Reichlin and Small, "Nowcasting: The real-time informational content of macroeconomic data", Journal of Monetary Economics 55 (2008), pp.665-676. The paper develops a formal method for measuring how each intra-monthly data release changes a current-quarter estimate of GDP growth. It handles large data sets with staggered release dates, so the most recent months have a "jagged edge" across series. Each new release updates the estimate; the revision is the release's "news" times its weight in the model. The model is a dynamic factor model in state space, and the parameters are estimated on historical data.

**Read in full on 23 December 2026.** The re-read confirms the design and adds four facts that matter for the desk. The panel is about 200 US monthly series published in 35 releases per month, grouped into a stylized calendar of 15 blocks (surveys, money and credit, labour and wages, industrial production, producer prices, consumer prices, GDP and income, housing, initial claims, interest rates, financial, and three mixed blocks). The model uses two static factors and two common shocks, estimated by principal components on a balanced panel and then a Kalman smoother on the ragged panel. The evaluation is pseudo real-time, January 1995 to December 2004, with the data collected in March 2005. Three findings: the marginal impact of a release depends on the order of arrival (with collinear blocks, only the block released first carries information); more information always reduces nowcast uncertainty; and financial variables enter as monthly averages assumed available only at month end, which understates their real-time impact. That last point supports treating market prices as a same-day signal in the desk, separate from the monthly release ledger.

**What changes in the build.**

1. **A state read is an estimate with a date, not a fact.** Every state record already has `data_cutoff`. Add `ragged_edge`: the last observed period for each input series at that date. The interface shows it. A growth read built on data through September and a claims series through the prior week is not the same information set as one with both through November.
2. **A release ledger.** Every release recorded in the changelog carries: series, release date, first-release value, the expectation made at the prior origin (the benchmark forecast, docs/09 section 4 item 6), the surprise, and the state dimensions it touches. Stage 1 records the fields. Stage 2 adds the news weights, which need a model.
3. **No nowcasting model in v0.** A dynamic factor model is expensive, needs a large clean panel, and is a forecasting tool. The desk is not a forecasting product. One DFM pilot can be considered at Stage 2, alongside the latent regime pilot, under the same gate: it must beat the benchmark on real-time data and be stable.
4. **A nowcast is not a structural forecast.** The paper says so, and the point matters for Nigeria and China, where relationships can break. A nowcast estimated before a break is misleading exactly when it is most needed.

**What does not change.** No new table. The release ledger is a view over the existing changelog and `rule_trial` records. No DFM in Stage 1.

### 8.2 Nigeria structural breaks: the register and the post-break window

**The source.** Hamilton, Time Series Analysis (1994): ch 22, "Modeling Time Series with Changes in Regime" (p.677), treats a one-time structural break as a special case of a change in regime: the parameters shift once and stay shifted. Ch 13.7 and 13.8 (pp.397-402) cover inference and time-varying parameters with the Kalman filter. Ch 16 (pp.454-472) covers deterministic trends and hypothesis tests on them. The practical point for the desk: a break is a regime change with a known or unknown date, and a model that pools across it is mis-specified.

**What changes in the build.** The register in section 4. The rules:

1. A break with a known institutional date (June 2023, May 2023, 2025) is split on, not searched for. The date is recorded with its source.
2. A break whose date is contested is estimated with a scan, and the estimate is logged as a trial.
3. No rule, percentile, or z-score pools across a break.
4. A rule is scored only with at least 24 monthly observations after its latest break. Below that the state is `provisional`.
5. A historical claim in text cannot span a break without saying so.

**What this means for Nigeria.** The usable history is short. Post-June-2023 is about three and a half years. Post-2025 rebasing is one to one and a half years. Many Nigeria state rules will be provisional for a while. This is the short-span caution from the real-time data papers, applied with force.

### 8.3 The upgrade test: from hypothesis to association to causal

The source review noted that the three edge types needed an explicit test for upgrading "hypothesis" to "empirical". The four types from docs/09 make the ladder explicit. Here is the test at each rung.

**Why causal is last.** The rungs rank claims by what they can support, not the order in which ideas arrive. A causal story enters at Rung 0 as a hypothesis. It climbs only when a measured association survives the six tests, and then when a design rules out the alternatives. Causal is last because it is the strongest claim and the easiest to get wrong. An association is something the data shows. A causal claim is a licence to act, and it contains an association plus a design. Skipping Rung 1 does not reach causality faster. It produces an untested story with a causal label.

**Rung 0: hypothesis.**

- Entry: any author. Required: a one-sentence mechanism; a falsifiable prediction (if X moves by this much, Y should do that within h months); the observation that would count against it; the date range when it can be tested; the source.
- Not allowed: numbers that look like an estimate.
- Rendering: dashed, rust.

**Rung 1: association.** This is the rung "empirical" used to hide. The test has six parts, and all six are recorded.

| Test | Question | Pass condition |
|---|---|---|
| A. Pre-registration | Was the trial written before the result was seen? | A `rule_trial` row exists with estimand, sample, vintage policy, break policy, and metric. |
| B. Estimand and out-of-sample | Is there a stable, measured relationship that survives new data? | Sign and size estimated on vintage data; beats a no-relationship benchmark (and the naive benchmark for forecast-type edges) on rolling-origin evaluation at 3, 6, and 12 months. |
| C. Stability | Is it one episode or one sub-sample? | Sign and size hold in two sub-samples and after leaving out the most influential episode. Sign flip fails. |
| D. Multiplicity | How many tests were run in this family? | The count is reported; a deflated threshold (or a Bonferroni-type adjustment) is applied. A single p-value is not enough. |
| E. Confounders | What else could produce this? | A written list of plausible common causes, and a note on why the edge is not causal. An empty list is a red flag. |
| F. Language | Does the text claim causation? | No "drives", "causes", "leads to" in the label or the text. |

Result: `edge_type = association`, `trial_id` set, confidence low, medium, or high from B and C. Rendering: dotted, slate.

**Rung 2: causal.** All of Rung 1, plus a claim card and the design tests from Hernan and Robins.

| Design test | Question | Pass condition |
|---|---|---|
| Consistency | Is the treatment a well-defined intervention? | What changes, for whom, by how much, when. "Tight policy" fails until it is "the policy rate rises 100 bp at meeting t". |
| Time zero | When does follow-up start? | Defined with `published_at`, not `obs_date`. Eligibility met at time zero. No look-ahead. |
| Exchangeability | Are treated and comparison groups exchangeable? | The adjustment set blocks every backdoor path on the time-unrolled graph; pre-treatment only; no colliders; no post-treatment controls. Or a design that does not need adjustment (instrument, event study, difference in differences, regression discontinuity) with its key assumption stated. |
| Positivity | Is there variation in every stratum? | Both treatment and comparison observed in each confounder stratum; overlap reported; where there is no variation, no estimate. |
| Selection | Was the sample selected on a common effect? | Selection nodes shown; no conditioning on a common effect of treatment and outcome, or on a descendant. |
| Interference | Do units affect each other? | Stated or ruled out. |

Then falsification checks, because exchangeability cannot be tested directly: a pre-trend or placebo pre-period; a placebo treatment date; a negative control outcome; a negative control exposure; and a sensitivity check on how strong an unmeasured confounder would have to be to explain the estimate.

Result: `edge_type = causal`, `claim_ref` and `trial_id` set. Rendering: solid, weighted by evidence.

**Demotion.** An edge can move down. If the out-of-sample sign flips, the stability check fails on new data, or the design assumption is contradicted, the edge is demoted: causal to association, or association to hypothesis. The demotion is recorded in `demotion_note`, the trial row is kept, and the edge renders at the lower rung. A demoted edge is not deleted.

**Worked examples.**

- Credit impulse to Chinese domestic demand: `association` after a trial. The source paper says it does not identify causality. If a design is later found, it can climb.
- Reserve accumulation to US yields: `hypothesis`. Two sources disagree on the sign.
- Oil supply shock to US CPI: `causal` only with an identified shock (the Kilian decomposition) and a claim card. A raw correlation of oil price and CPI is an `association` at best.
- "Tight policy slows growth" from a regression that controls for current output and inflation: fails the post-treatment control rule. Stays `hypothesis` or `association`.

**Where it lives.** docs/04 section 3 (graph rules), docs/09 section 2 (claim cards), and this section. The schema gets two columns on `causal_edge`: `promoted_at` and `promotion_ref`.

---

## 9. How the build changes

### 9.1 Schema amendments (docs/08 section 4.2)

| Object | Change |
|---|---|
| `causal_edge` | Add `promoted_at` (date of last promotion or demotion) and `promotion_ref` (trial id or claim id). Add `demotion_note` (nullable). |
| `series` | `breaks` (already in the table) now references the ids in `config/breaks/`. No new column. |
| `rule_trial` | Add `break_policy` (nullable: which breaks were excluded or split on). |
| `state_record` | Evidence for Nigeria records carries `post_break_months` and a `provisional` flag when below 24. |
| `config/breaks/<break_id>.yaml` (new config) | The structural break register. Not a table. |
| `config/scenarios.toml` (new config) | Named scenarios: dollar crash, digital dollarisation, oil supply shock, and others as needed. |

Table count stays at thirteen tables and three views.

### 9.2 Config and pipeline additions

- `config/breaks/`: one file per break, with id, date, source, affected series, and the split rule.
- `config/scenarios.toml`: named tail scenarios with trigger and transmission channel.
- Pipeline node `release_ledger`: records first value, prior expectation, surprise, and ragged edge. Stage 1 writes the fields; Stage 2 adds news weights.
- Pipeline node `breaks`: applies break masks to derived series and state rules; a rule that spans a break without a split fails.
- Validation rules: an association edge without a trial row fails; a causal edge without a claim card fails (already in docs/09); a state record scored across a break fails; a Nigeria record with fewer than 24 post-break months must set `provisional`; a credit impulse not scaled by GDP fails; a forward curve shown without the break-even label fails.

### 9.3 Adopt now versus later

| Stage | What is adopted |
|---|---|
| Round 4 (now) | Freeze the promotion test (section 8.3) and assign a rung to the first twelve US edges; define the release ledger fields; confirm the break register schema; confirm the scenario list. |
| Stage 1 (US skeleton) | Release ledger fields; ragged edge shown; edge promotion columns; no new series. |
| Stage 2 (China) | Credit impulse definition; TSF composition; saving-investment balance; augmented deficit. |
| Stage 3 (Nigeria) | Break register active; post-break scoring; provisional labels; default-history prior; stablecoin context series; NDU and MPC calendar. |
| Stage 4 (Commodities) | Oil shock mix reading; curve and inventory mechanics; ICCO quarterly source; cocoa storage logic. |
| Stage 5 (Assets) | Currency-consistent valuation; double-counting check; normalised earnings; crypto NVT; stablecoin class; scenario register. |
| Stage 6 (Theses and models) | DFM nowcast pilot if wanted; break-date scans; shock decomposition estimates. |
| Never in v0 | A nowcasting engine; a causal estimation engine; target prices; stablecoin state inputs. |

---

## 10. What Round 4 must now answer

Round 4 was already going to lock the five US state rules and the five method items in docs/09 section 8. Add three:

1. **Edge rungs and promotion test.** Freeze the test in section 8.3. Label the first twelve US graph edges with a rung. Identify which have a trial row and which have a claim card.
2. **Release ledger format.** Fields for the ledger and for the ragged edge. Which series feed it in Stage 1.
3. **Scenario register.** Confirm the named scenarios and their triggers for the US module.

The Nigeria break register, the China credit changes, and the commodity and asset changes are not Round 4 items. They are recorded now and adopted in their stages.

---

## 11. Open items

Pending:

1. **CBN archive depth.** The MPC communiques page checked on 23 December 2026 lists 2026 only (304th to 308th meetings). A long policy-rate history needs the CBN statistics database or annual reports. Check at Stage 3. Default stands (D40): history from the statistics database.
2. **The 24-month provisional threshold.** This is a desk design choice (D40), not a sourced number. Revisit when Nigeria has enough post-break months to score a first rule.
3. **Full curve set on the US Market pricing tile (D41).** The ten curve pairs and the four regimes need 3m, 2y, 5y, and 30y alongside the 10y. That is a scope addition of four nominal series beyond the 15 in D22. Accepted by the owner on 23 December 2026: the US count is 19. See docs/11 section 7 and docs/12.

Resolved or given a default on 23 December 2026:

- **NBS GDP rebasing release.** Received and read on 23 December 2026. Figures verified against the release and absorbed in section 4: base year 2019, nominal GDP 2024 N372.82tn, 35.4 percent above the old base, services 53.09 percent of 2019 GDP, real estate now above crude oil. The secondary reports matched.
- **Journal PDF.** `_JOURN~1.PDF` received and read on 23 December 2026: Giannone, Reichlin and Small, JME 55 (2008) 665-676. Notes added to section 8.1. No change to D37 (no nowcasting model in v0).
- **Kilian and Hamilton joint paper.** List error, not a gap. Three Kilian papers cover the ground. Hamilton's oil work can be added later if supplied.
- **Image-only sources.** Obstfeld and Rogoff, Hamilton, Kim and Nelson, and the two scanned Cartoon Economics volumes are deferred until OCR is available. No rule or number relies on them. Citations are chapter-level only.
- **ICCO terms of use.** Verified on 23 December 2026 from the ICCO Publications Order Form 2026 and its Terms and Conditions (read in full). The Quarterly Bulletin of Cocoa Statistics is a paid annual subscription: Volume 52 (2026), four issues, EUR 1,500 per year in Excel, PDF, or print; daily and monthly cocoa prices before the 2024/25 cocoa year EUR 300; monthly market report EUR 300; all publications package EUR 2,000; customised 15-year data EUR 1,500. Licence: internal and non-commercial analytical use only; no reproduction, distribution, resale, or third-party availability as part of a product, database, or service; derived charts and analyses may be published with clear ICCO citation and the Secretariat informed. Default stands until the owner decides whether to subscribe: citation-only, never stored. If the owner subscribes, the Excel Bulletin can be stored in the local store only (not exported, not in any public repo) because the licence is non-transferable and non-commercial. No source code or export may carry ICCO data. Cocoa price series still come from primary market or World Bank Pink Sheet routes.
- **Peer-to-peer naira premium.** Nairarates.ng was checked live on 23 December 2026 as a candidate source (owner suggestion). It is a WordPress aggregator showing CBN, commercial bank, and black market rates. It has no terms page, no methodology, no documented API, a broken Black Market page (404), and its CBN USD/NGN snapshot is dated 12 July 2026. Not adopted as a source. Default stands: not collected in v0 (D40). If a parallel-rate series is ever added it must be labelled as a third-party aggregator reading, context only, and never a state input.
- **BIS 2026 papers.** Routine refresh at the point of use. Not a blocker.
- **US Market pricing tile.** No carry or earnings-yield read in Stage 1 (D38, accepted by the owner on 23 December 2026). D41 then added the four curve series: 19 in total.
- **Global Flows link list.** Opened link by link and studied for adoption on 23 December 2026. Adopted content is in `docs/11_globalflows_adopted.md`; per-link outcomes are in `research/globalflows_resolved.csv`. 339 of 394 links identified; 14 read in full; 134 captured; 191 resolved to title and abstract; 55 unread.
