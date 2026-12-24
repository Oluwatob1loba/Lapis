# State Variable Framework v1

Status: detailed variable inventory. The product definition is now `docs/00_problem_definition_v1.md` (24 December 2026); this file stays as the inventory of state variables per country and object. Not final.

Purpose: define what the desk measures, how each measurement becomes a state, and how each state is shown honestly. The framework is country-separated for macro. Commodities (oil and cocoa) are separate workstreams with links into countries, not the lens for any country.

---

## 0. The variable record

Every variable in the desk must have a complete record. If a field is missing, the variable is not ready for the state board.

| Field | Meaning |
|---|---|
| ID | Stable key, e.g. `US.S3.CPI_CORE`. |
| Name | Plain-English name. |
| Definition | Exact formula or construction, including units and seasonal adjustment. |
| Transformation | What the desk computes from the raw series: level, change, 3m annualized, z-score, percentile, contribution, breadth. |
| Frequency and lag | Native frequency, typical release lag, revision behaviour. |
| Source | Publisher, series ID, URL, licence or terms note. |
| Vintage | Whether point-in-time history exists and how it is stored. |
| Visual form | Which statistical chart shows this variable best. |
| Causal role | Which identity or transmission edge it belongs to. |
| Caveats | Known breaks, rebasing, definition changes, missing periods, credibility issues. |

Rules:

1. Observed, derived, and estimated values are tagged differently. A derived value shows its formula and inputs. An estimate shows its model and uncertainty.
2. Missing is a state. No silent interpolation. Show last good date and age.
3. Every value carries an as-of date and a vintage. A revised number never pretends it was known earlier.
4. Every state label is traceable to the variables and rules behind it. No black-box composite in v1.
5. No buy or sell colours. State labels are neutral words. Price colour convention is a separate decision for later.

---

## 1. Generic state schema

Eight dimensions. Countries use the ones that matter; they are not forced into symmetry.

| Code | Dimension | Core question |
|---|---|---|
| S1 | Growth momentum | Is activity accelerating or slowing, and what is carrying it? |
| S2 | Slack and capacity | How much spare capacity is there in labour and capital? |
| S3 | Inflation | Is inflation easing, sticky, or rising, and why? |
| S4 | Policy stance | Is monetary and fiscal policy tight or loose in real terms, and what is forced next? |
| S5 | Liquidity and credit | Is money and credit expanding or contracting, and where is it going? |
| S6 | External and FX | Is the external constraint easing or binding? |
| S7 | Financial conditions and risk | Is the system calm, watching, or stressed? |
| S8 | Market pricing and valuation | What is already priced? |

State labels are words, not signals:

- Growth: Expanding / Neutral / Contracting.
- Inflation: Easing / Sticky / Rising.
- Policy: Easing / On hold / Tightening.
- Liquidity: Ample / Neutral / Tight.
- External: Buffered / Stressed / Scarce.
- Risk: Calm / Watch / Stressed.

How a state is computed in v1:

- Level: latest value.
- Direction: 1m and 3m change, and 3m annualized momentum.
- Position: percentile and z-score against a documented history window (default 10 years, or full history if shorter; show the window).
- Breadth: share of components moving in the same direction.
- Rule: a documented decision rule per state, reviewed by the owner. Start with simple rules, not composites. Composites come only after the components are trusted.

---

## 2. United States

The US sets the global price of money. Its state is the first input to almost every other country and asset in scope.

### S1 Growth momentum

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Real GDP | BEA real GDP, QoQ SAAR and YoY. Contribution of C, I, G, net exports. | Quarterly, BEA. | Stacked area of contributions, line of growth. |
| Final sales to private domestic purchasers | Real GDP less inventories, government, and net exports. Core private demand. | Quarterly, BEA. | Line with recession bands. |
| Personal consumption | Real PCE, goods vs services. Retail sales control group. | Monthly, BEA and Census. | Small multiples. |
| Core capex | Nondefense capital goods orders ex-aircraft; business fixed investment. | Monthly, Census; quarterly, BEA. | Line, YoY. |
| Housing | Starts, permits, existing home sales, 30y mortgage rate. | Monthly, Census and Freddie Mac. | Small multiples. |
| Industrial production | IP and capacity utilisation. | Monthly, Fed. | Line with percentile band. |
| Inventories | Inventory-to-sales ratio. | Monthly, Census. | Line. |
| Activity nowcast | Atlanta Fed GDPNow, NY Fed Nowcast. | Weekly or daily. | Line vs official GDP. |
| Surveys | ISM or S&P Global PMI, regional Fed surveys. Verify free access. | Monthly. | Diffusion index with 50 line. |
| Output gap | (Real GDP minus CBO potential GDP) / potential GDP. | Quarterly, CBO. | Area around zero. |
| Recession indicators | Sahm rule (3m avg U3 minus 12m low); curve slope. | Monthly or daily. | Line with threshold. |

### S2 Slack and capacity

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Payrolls | Nonfarm payrolls, level and 3m average change. | Monthly, BLS. | Line and bar. |
| Unemployment | U3, U6, participation, prime-age employment-population ratio. | Monthly, BLS. | Small multiples. |
| Claims | Initial and continuing claims. | Weekly, DOL. | Line with percentile band. |
| Openings and flows | JOLTS openings, quits, hires; openings per unemployed person. | Monthly, BLS. | Line. |
| Wages | Average hourly earnings, ECI, unit labour costs. | Monthly or quarterly, BLS. | Line, YoY. |
| Slack gap | U3 minus CBO natural rate; employment gap. | Monthly. | Band around zero. |

### S3 Inflation

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Headline and core | CPI and PCE, headline and core. YoY and 3m annualized. | Monthly, BLS and BEA. | Line with 2% target. |
| Contributions | CPI components: food, energy, core goods, shelter, core services ex-shelter. Contribution to YoY in percentage points. | Monthly, BLS. | Stacked bar contributions. |
| Breadth | Share of CPI components above 3% YoY, or diffusion index. | Monthly, BLS. | Area chart. |
| Trimmed and sticky measures | Dallas Fed trimmed mean PCE; Cleveland Fed median CPI; Atlanta Fed sticky CPI. | Monthly. | Small multiples. |
| Producer and import prices | PPI final demand and core; import prices. | Monthly, BLS. | Line. |
| Expectations | 5y and 10y breakevens; 5y5y; UMich 1y and 5y; NY Fed SCE. | Daily, monthly. | Line with anchor line. |
| Real policy rate | Policy rate minus core PCE YoY, and minus expected inflation. | Monthly. | Line with zero. |
| Inflation gap | Core PCE YoY minus 2%. | Monthly. | Bar around zero. |

### S4 Policy stance, fiscal, and liquidity

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Policy rate | Fed funds target range, EFFR, SOFR. | Daily, Fed and NY Fed. | Step line. |
| Real rate vs r-star | Real policy rate minus Laubach-Williams or Holston-Laubach-Williams estimate. | Quarterly estimate, NY Fed. | Line with uncertainty band. |
| Policy path | OIS or futures implied path; SEP dot plot. | Daily and quarterly. | Dot plot. |
| Balance sheet | Fed total assets, reserves, ON RRP, TGA. Net liquidity = assets minus TGA minus RRP (label as approximation). | Weekly and daily, Fed and Treasury. | Stacked area and line. |
| Money | M2, M1. | Monthly, Fed. | Line, YoY. |
| Financial conditions | Chicago Fed NFCI and subindices; St. Louis Fed Financial Stress Index. | Weekly. | Line with zero. |
| Bank credit | Bank credit, C&I loans, consumer credit; SLOOS lending standards. | Weekly or monthly, Fed. | Line and bar. |
| Fiscal balance | Federal deficit, 12m sum; primary deficit. | Monthly, Treasury. | Bar. |
| Debt | Debt held by public / GDP; interest cost / GDP; effective interest rate. | Quarterly, Treasury and BEA. | Line. |
| Fiscal impulse | Change in cyclically adjusted primary deficit / potential GDP. | Quarterly estimate. | Bar. |
| Debt dynamics | r minus g; primary balance. | Quarterly. | Scatter and line. |
| Issuance and auctions | Gross and net coupon issuance, bills share, refunding calendar, bid-to-cover, tail. | Monthly and quarterly, Treasury. | Calendar and bars. |
| Calendar | FOMC dates, SEP, Treasury refunding, auctions. | Calendar. | Timeline. |

### S5 External and S6 Market pricing

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Trade and current account | Goods and services trade balance; current account / GDP; NIIP. | Monthly and quarterly, Census and BEA. | Line and area. |
| Dollar | Broad dollar index; DXY. | Daily, Fed and market data. | Line. |
| Capital flows | TIC flows. | Monthly, Treasury. | Bar. |
| Yield curve | 2y, 5y, 10y, 30y nominal; TIPS real yields; breakevens; 3m-10y and 2s10s slopes; ACM term premium. | Daily, Treasury, FRED, NY Fed. | Curve chart plus history. |
| Curve regime (derived) | Per pair: direction of yields (bull or bear) and of the long-minus-short spread (steeper or flatter) over a stated window. Four labels: bull steepener, bear steepener, bull flattener, bear flattener. Descriptive only (rates rule 4). Label names the pair and both axes (rates rule 1). | Daily, derived from own yields. | Small multiples, one row per pair. |
| Rate attribution (derived) | Nominal yield = real yield + breakeven at the same maturity. Same test on the real, breakeven, and forward curves (rates rule 2). | Daily, derived. | Stacked contributions. |
| Risk curve map | Transmission rows: policy rate to front end, front end to belly to long end, long end to credit and equities, rates to FX through the basis (docs/11 section 3). | Derived. | Transmission map (docs/08 section 5.1). |
| Equity valuation | S&P 500 and Nasdaq; forward P/E; earnings growth; earnings yield minus 10y yield. | Daily and monthly. | Line and scatter. |
| Credit spreads | IG and HY OAS. | Daily, ICE BofA via FRED. | Line. |
| Volatility | VIX, MOVE. | Daily. | Line. |
| Commodities | Brent, WTI, gold, copper. | Daily. | Line. |

Curve reads follow docs/11. The ten pairs (3m2s, 3m5s, 3m10s, 3m30s, 2s5s, 2s10s, 2s30s, 5s10s, 5s30s, 10s30s) and the four regimes need 3m, 2y, 5y, and 30y alongside the 10y; that full set is D41, accepted by the owner on 23 December 2026 (15 to 19 US series). The long end is expected short rates plus term premium and is never read as a pure policy forecast (rates rule 3).

---

## 3. China

China sets the global credit and industrial cycle. The flow of new credit and the property stock matter more than headline GDP.

Read the credit numbers as flows and the external balance through saving minus investment. The credit impulse is the change in the 12-month flow of credit divided by GDP: `((C_t - C_{t-12}) - (C_{t-12} - C_{t-24})) / Y_{t-12}`. It is an identity, not an estimate. Stock growth is context, not a state input. Total social financing is read by composition (bank loans, shadow credit, government bonds), because the same total with a different mix has different risk and persistence. The current account equals saving minus investment; a surplus that shrinks because investment collapsed is not a rebalancing. The fiscal stance uses an augmented deficit because off-budget funds and policy bank lending sit outside the headline. See docs/10 section 2.

### S1 Growth momentum

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Real GDP | NBS real GDP, YoY and QoQ. Expenditure contributions: final consumption, capital formation, net exports. | Quarterly, NBS. | Stacked contributions. |
| Industrial production | YoY; manufacturing, utilities, mining. | Monthly, NBS. | Line. |
| Retail sales | YoY; goods vs services. | Monthly, NBS. | Line. |
| Fixed asset investment | YoY; manufacturing, infrastructure, real estate. | Monthly, NBS. | Stacked bars. |
| Property | 70-city new home prices (MoM and YoY); property investment, starts, sales area and value, developer funding, land sales. | Monthly, NBS. | Small multiples. |
| Trade | Exports and imports, USD YoY; trade balance. | Monthly, China Customs. | Line and bar. |
| PMI | Official manufacturing and non-manufacturing; Caixin if free. | Monthly, NBS and S&P Global. | Line with 50. |
| Services | Services production index. | Monthly, NBS. | Line. |
| Labour | Surveyed urban unemployment; youth unemployment. | Monthly, NBS. | Line. |
| Credit impulse | Change in the 12-month flow of credit divided by GDP (second difference of the stock, scaled). | Monthly. | Line with zero. |
| Property cycle state | Price momentum, inventory, starts, sales. | Monthly. | Heatmap and small multiples. |

### S2 Prices

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| CPI | YoY; food, non-food, core. | Monthly, NBS. | Line and components. |
| PPI | YoY; means of production vs consumer goods. | Monthly, NBS. | Line. |
| GDP deflator | YoY. | Quarterly, NBS. | Line. |
| Deflation breadth | Share of CPI and PPI components negative. | Monthly. | Area. |
| Real rates | LPR minus CPI and minus PPI. | Monthly. | Line. |
| Margins proxy | PPI minus CPI. | Monthly. | Line. |

### S3 Credit and liquidity

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Total social financing | Stock and flow; TSF / GDP; composition shares: RMB loans, shadow credit (trust and entrusted loans, acceptances), government bonds, equity. | Monthly, PBOC. | Stacked area and bars. |
| New RMB loans | Household vs corporate; medium and long term vs short term. | Monthly, PBOC. | Stacked bars. |
| Credit impulse | As above. | Monthly. | Line. |
| Money | M1 and M2 YoY; M1 minus M2 gap. | Monthly, PBOC. | Line. |
| Policy rates | 7-day reverse repo, MLF, LPR 1y and 5y, RRR. | As announced, PBOC. | Step line. |
| Open market operations | Net OMO injection; MLF; PSL. | Daily and monthly, PBOC. | Bars. |
| Government bonds | 2y and 10y CGB yields; curve slope. | Daily, ChinaBond or market data. | Curve and history. |
| Local government bonds | Special bond issuance; debt swap programs. | Monthly, Ministry of Finance. | Bars. |
| Shadow credit | Trust loans, entrusted loans. | Monthly, PBOC. | Stacked area. |

### S4 Policy and external

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Policy stance | Rate cuts, RRR cuts, liquidity injections; real policy rate. | Event and monthly. | Step line. |
| Currency | CNY central parity fixing, CNY spot, CNH; CNY minus CNH spread; CFETS basket. | Daily, PBOC and market data. | Line and spread. |
| Reserves | FX reserves; SAFE bank FX settlement; cross-border receipts and payments. | Monthly, PBOC and SAFE. | Line. |
| Fiscal | General public budget deficit; special bonds; local debt swap; augmented deficit (adds off-budget funds and policy bank lending where available); the included items are listed. | Monthly and annual, Ministry of Finance. | Bars. |
| Policy calendar | Politburo meetings, Central Economic Work Conference, NPC, PBOC announcements. | Calendar. | Timeline. |
| External balance | Current account / GDP; saving minus investment, with the split of any change (investment fell or saving fell); trade surplus; FDI; portfolio flows via Stock Connect; external debt; reserves. | Quarterly and monthly. | Line and bar. |
| Commodity imports | Oil, iron ore, copper imports, YoY. | Monthly, Customs. | Line. |
| REER | Real effective exchange rate. | Monthly, BIS. | Line. |

### S5 Market pricing

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Equities | CSI 300, Shanghai Composite, Hang Seng (Hong Kong, China); P/E; earnings growth. | Daily. | Line. |
| Rates and credit | CGB 10y; onshore vs offshore credit spreads. | Daily. | Line. |
| Currency stress | CNY/CNH spread; fixing vs spot gap. | Daily. | Line and area. |
| Property market | Prices, sales, rents where free. | Monthly. | Heatmap. |

---

## 4. Nigeria

Nigeria is not an oil story with a country attached. GDP was rebased; services, agriculture, trade, manufacturing, telecoms, and real estate carry most activity. Oil remains a major fiscal and export channel, and it matters through FX, reserves, and government revenue. It is one channel, not the whole model.

Cocoa is a required commodity workstream. Its direct weight in Nigeria's macro is small relative to oil and services. Do not confuse tracking cocoa with cocoa driving Nigeria.

Structural breaks: Nigeria's series cross known breaks. Recorded breaks are the June 2023 FX unification, the May 2023 fuel subsidy removal, and the 2025 GDP and CPI rebasing. Rules, percentiles, and z-scores are computed on the post-break sample only. Pre-break history is shown in grey as a different regime, with the break marked. A rule is scored only with at least 24 monthly observations after its latest break; below that the state is labelled `provisional`. Nigeria has defaulted five times since 1960, more often than any other country in the same period, so the stress thresholds for reserves and spreads are set lower than for a country with a clean record. See docs/10 section 4.

### S1 Growth momentum

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Real GDP | NBS rebased real GDP, QoQ and YoY. Oil vs non-oil. | Quarterly, NBS. | Line and area. |
| Sector growth | Agriculture, industry (manufacturing, oil, construction), services (trade, telecoms, real estate, finance). | Quarterly, NBS. | Heatmap and bars. |
| GDP per capita | Real GDP / population. | Quarterly and annual. | Line. |
| PMI | Stanbic IBTC Nigeria PMI, if free. | Monthly. | Line with 50. |
| Business expectations | CBN business expectations survey: composite, employment, production. | Monthly or quarterly, CBN. | Line. |
| Consumer confidence | CBN or NBS survey, if free. | Quarterly. | Line. |
| Credit to private sector | Real growth; credit / GDP. | Monthly, CBN. | Line. |
| Trade activity | Imports and exports, real or volume proxies. | Monthly, NBS and Customs. | Line. |

### S2 Prices

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| CPI headline | YoY and MoM. | Monthly, NBS. | Line. |
| Core inflation | YoY. | Monthly, NBS. | Line. |
| Food inflation | YoY; farm produce vs processed; imported food where available. | Monthly, NBS. | Stacked bars. |
| Non-food inflation | YoY. | Monthly, NBS. | Line. |
| Energy and fuel | PMS, diesel, electricity tariff. | Monthly or event. | Step line. |
| FX pass-through | NGN/USD change vs CPI, lagged. | Monthly. | Scatter with lag. |
| Expectations | CBN or NBS inflation expectations, if free. | Quarterly. | Line. |
| GDP deflator | YoY. | Quarterly. | Line. |
| Real rates | MPR minus CPI; T-bill yield minus CPI. | Monthly. | Line with zero. |
| Breadth | Share of CPI basket above a threshold, e.g. 10% YoY. | Monthly. | Area. |

### S3 Monetary policy and rates

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Policy rate | MPR, corridor, CRR, liquidity ratio. | As announced, CBN. | Step line. |
| T-bill yields | 91d, 182d, 364d. | Daily or auction, CBN and FMDQ. | Curve and history. |
| OMO yields | OMO stop rates and net issuance. | Auction, CBN. | Bars and line. |
| FGN bond yields | 5y, 10y, 20y; curve slope. | Daily or auction, FMDQ and DMO. | Curve chart. |
| Banking liquidity | OMO net, interbank OBB and OPR, standing facility, CRR. | Daily or monthly, CBN. | Line and bars. |
| Money and credit | M1, M2, M3; credit to private sector vs credit to government. | Monthly, CBN. | Line and stacked area. |
| CBN balance sheet | Assets; Ways & Means advances to government. | Monthly, CBN. | Line. |
| MPC calendar | MPC dates and decisions. Communiques are the dated primary source, about six a year; the CBN page listed the 304th meeting (24 February 2026) to the 308th (23-24 November 2026). | Calendar, CBN. | Timeline. |

### S4 External and FX

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Official FX rate | NAFEM/NFEM rate; CBN official rate. | Daily, CBN and FMDQ. | Line. |
| Parallel FX rate | Reported parallel rate from a documented public source. | Daily or weekly. | Line. |
| FX spread | Parallel minus official, in naira and percent. | Daily or weekly. | Area and line. |
| Reserves | Gross FX reserves; import cover in months; reserves vs short-term debt. | Monthly, CBN. | Line. |
| FX turnover | NAFEM turnover; FX inflows. | Daily or monthly, FMDQ and CBN. | Line. |
| Current account | Current account / GDP; trade balance. | Quarterly, CBN and NBS. | Line. |
| Exports | Oil vs non-oil exports; volumes and values. | Monthly or quarterly, NBS and Customs. | Stacked bars. |
| Remittances | Inflows. | Quarterly or annual, CBN and World Bank. | Line. |
| Capital flows | FDI, portfolio, Eurobond issuance. | Quarterly, CBN and DMO. | Bar. |
| External debt | Stock, currency composition, debt service. | Quarterly, DMO and CBN. | Line and bars. |
| Eurobond spreads | Yield or spread on Nigeria Eurobonds. | Daily or weekly, market data. | Line. |
| Stablecoin leakage | Dollar stablecoin supply; peer-to-peer naira premium over the official rate where measurable. Context series only, not a state input in Stage 1. | Weekly or monthly, to verify. | Line and spread. |
| REER | Real effective exchange rate. | Monthly, BIS. | Line. |

### S5 Fiscal

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Fiscal balance | Federal deficit; primary balance; as % of GDP. | Monthly and annual, OAGF and CBN. | Bars. |
| Public debt | Total; domestic vs external; debt / GDP. | Quarterly, DMO. | Stacked area. |
| Debt service | Debt service / revenue; interest / revenue. | Quarterly or annual, DMO. | Line. |
| Revenue | Oil vs non-oil revenue; tax / GDP. | Monthly or quarterly, OAGF, FIRS, CBN. | Stacked bars. |
| FAAC | Monthly distribution. | Monthly, OAGF or NBS. | Line. |
| Ways & Means | CBN advances to government; securitisation. | Monthly, CBN. | Line. |
| Subsidies | Fuel and electricity subsidy costs, if published. | Monthly or annual. | Bars. |
| Issuance calendar | FGN bond, T-bill, Eurobond issuance and maturities. | Calendar, DMO. | Timeline. |
| Debt dynamics | r minus g; primary balance. | Quarterly estimate. | Scatter and line. |

### S6 Real economy and NGX

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Credit depth | Private credit / GDP. | Quarterly. | Line. |
| Capacity utilisation | Manufacturing capacity utilisation. | Quarterly or annual, CBN. | Line. |
| Labour | Unemployment, underemployment, participation. | Quarterly, NBS. | Line. |
| NGX index | All-Share Index; market cap. | Daily, NGX. | Line. |
| NGX valuation | P/E, dividend yield; earnings yield minus T-bill yield. | Daily or monthly. | Line and scatter. |
| NGX liquidity | Turnover, volume, foreign vs domestic participation. | Daily or monthly, NGX. | Line and stacked area. |
| NGX sectors | Banking, industrial, oil and gas, consumer goods. | Daily. | Heatmap. |
| Real equity return | Nominal return minus CPI. | Monthly. | Line. |

---

## 5. Crypto fundamental layer (portable across coins)

The layer is a schema, not a fixed coin list. It starts with Bitcoin and Ethereum, and accepts more coins through a registry. Meme coins and assets without verifiable fundamentals are excluded. The schema must port across coin types: store-of-value, smart-contract platform, DeFi, exchange token, stablecoin, infrastructure.

### 5.1 Dimensions

| Code | Dimension | What it asks | Example metrics |
|---|---|---|---|
| C1 | Supply and issuance | Is the supply schedule hard, transparent, and priced in? | Circulating and max supply; annualised issuance; emission curve; next halving or unlock; burn; staking ratio; real staking yield. |
| C2 | Demand and adoption | Are people actually using it, or only trading it? | Active and new addresses; transaction count; adjusted transfer volume; fees paid; fee revenue; unique holders; developer activity; TVL where relevant; stablecoin supply; ETF and institutional flows; exchange net flows. |
| C3 | Value accrual | Does the protocol's activity reach the token holder? | Fee revenue to token holders; buybacks and burns; treasury; P/F and P/S ratios; network value to transaction volume (NVT) as a context metric; market cap / TVL; real yield; for Bitcoin: fee revenue, miner revenue, hash rate, cost of production; for stablecoins: reserves, yield, peg. |
| C4 | Liquidity and market structure | Can size enter and exit without moving price? What does leverage look like? | Market cap; FDV; float; volume; volume / market cap; exchange concentration; depth and spread; perp open interest; funding rate; basis; futures term structure; liquidation data; CEX vs DEX. |
| C5 | Network security and decentralisation | Is the network secure and credibly neutral? | Hash rate; validator count; staking ratio; Nakamoto coefficient; client diversity; node count; governance concentration. |
| C6 | Token structure and risks | Who gets what, when, and what can break? | Vesting and unlock schedule; team, foundation, and insider allocations; treasury; utility; legal and regulatory status; smart contract, bridge, oracle, and chain risk. |
| C7 | Macro and cross-asset | What drives it beyond its own story? | Beta to BTC; correlation to real yields, dollar, equities, global liquidity; sensitivity to risk appetite. |
| C8 | Qualitative moat | Does it have a durable reason to exist? | Network effects; switching costs; developer ecosystem; fee market sustainability; competition; regulation. |

### 5.2 Portability rule

Every coin in the registry maps to the same eight dimensions. Asset-specific metrics are proxies, not exceptions. The desk stores the mapping and marks fields as required, optional, or not applicable.

| Coin type | C1 supply | C2 adoption | C3 value accrual | C4 liquidity | C5 security |
|---|---|---|---|---|---|
| Store of value (BTC) | Hard cap, halving, issuance | Active addresses, fees, ETF flows | Fee revenue, miner economics, hash rate | Spot and perp volume, funding, basis | Hash rate, node and client diversity |
| Smart-contract platform (ETH, SOL) | Issuance, burn, staking ratio | Active addresses, fees, TVL, developers | Fee revenue, burn, staking yield | Perp funding, basis, DEX and CEX volume | Validator count, client diversity |
| DeFi protocol (UNI, AAVE) | Emissions, unlocks | TVL, unique users, volume | Fees to holders, buybacks, treasury | Token liquidity, governance | Contract and oracle risk |
| Exchange token (BNB) | Burn, issuance | Exchange volume, users | Fee discounts, burns, exchange revenue | Token liquidity, exchange health | Exchange solvency and regulation |
| Stablecoin (USDC, USDT) | Supply, mint and burn | Payment and trading use | Reserve yield, peg | Pair liquidity, redemption | Reserve quality, issuer risk |

### 5.3 Registry inclusion checklist

A coin can enter the registry only if it passes all of these:

- Not a meme coin or a copy without a distinct mechanism.
- At least two years of live history, or a clearly labelled exception.
- Listed on at least two reputable venues with meaningful depth.
- Transparent supply schedule and verifiable on-chain contract.
- A documented team or foundation, or a credibly decentralised governance process.
- A clear answer to: what does the token do, and who pays for it?
- No known active enforcement action or unresolved fraud allegation that would disqualify it.
- Stablecoins pass a separate check: reserves and their quality, peg history, redemption terms, issuer risk, and jurisdiction. A stablecoin is not judged by the same checklist as a smart-contract platform.

Exclusion is a state, not a deletion. A coin removed from the registry keeps its history and the reason for removal.

### 5.4 What this layer is not

It is not a price prediction layer. It is not a social sentiment layer. It does not treat on-chain activity as automatically valuable. It separates usage from speculation and asks whether value reaches the token holder.

A valuation built on the equation of exchange (market size, share, velocity, discount rate, supply at the horizon) is a scenario with stated assumptions, not a target price. The source book's own warning applies: garbage in, garbage out. A discount rate of 30 percent or more is an assumption, not a finding. Network value to transaction volume is shown with its caveat: the equilibrium ratio is unknown and the denominator is noisy. The Bitcoin supply schedule and difficulty adjustment are rules, stored as identities; mining cost is not a price floor. See docs/10 section 7.

---

## 6. Commodities: oil and cocoa

Both are required. They are separate workstreams. Oil links into Nigeria through fiscal revenue, exports, FX, and reserves. Cocoa links into Nigeria through a small export channel and into West Africa through supply. Neither is the master lens for Nigeria.

Both are storable commodities, so both use the same storage logic: the forward curve is set by financing and storage cost against the convenience yield of holding the physical good. An upward curve (contango) and a downward curve (backwardation) are prices, not forecasts. Inventories and volatility move inversely. Oil is read as a mix of three shocks (supply, global aggregate demand, oil-specific precautionary demand), not as one price. See docs/10 section 5.

### 6.1 Oil

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Price | Brent, WTI, Bonny Light. | Daily. | Line. |
| Shock mix | Which of the three shocks has driven the price: supply, global aggregate demand, oil-specific precautionary demand. Literature-based reading, not a desk estimate. | Monthly. | Stacked contribution or labelled band. |
| Curve | Front month vs 12-month; backwardation or contango; convenience yield versus financing and storage cost. | Daily. | Curve and line. |
| Inventories | OECD commercial stocks; US EIA crude and products. | Weekly and monthly. | Line with seasonal band. |
| Supply | OPEC+ production, quotas, compliance; US shale; Nigeria production. | Monthly, OPEC, EIA, NNPC. | Stacked area and bars. |
| Demand | Global and China oil demand; refinery runs. | Monthly, IEA, EIA. | Line. |
| Positioning | CFTC managed money positioning. | Weekly, CFTC. | Line. |
| Nigeria link | Oil production, exports, NNPC remittances, oil revenue. | Monthly, NNPC, CBN, NBS. | Line and bars. |

### 6.2 Cocoa

| Variable | Definition and transform | Freq / source | Visual |
|---|---|---|---|
| Price | ICE cocoa (London and New York); ICCO daily price. | Daily, ICE and ICCO. | Line. |
| Curve | Front vs deferred; shape read through convenience yield. | Daily. | Curve. |
| Supply | Production in Côte d'Ivoire, Ghana, Nigeria, Cameroon; arrivals; stocks. ICCO Quarterly Bulletin (February, May, August, November; data from 1960) is the primary source; Pink Sheet monthly is the fallback. | Quarterly or monthly, ICCO, national boards. | Line with seasonal band. |
| Demand | Grindings in Europe, Asia, North America. | Quarterly, regional associations. | Line. |
| Weather and disease | Rainfall, El Niño, black pod, swollen shoot. | Monthly or event. | Anomaly map or index. |
| Policy | EU deforestation regulation; export taxes; farmgate prices. | Event. | Timeline. |
| Nigeria link | Nigeria production, exports, cocoa board prices. | Monthly or annual. | Line. |

---

## 7. Cross-country transmission variables

These are the nodes that connect the country models. They appear on the transmission map with typed edges.

- US real yields (2y and 10y TIPS).
- US dollar (broad index).
- Global liquidity: Fed balance sheet, ON RRP, TGA, M2.
- China credit impulse.
- Global demand: China imports, global trade, industrial production.
- Commodity prices: oil and cocoa.
- EM risk: EMBIG spread, VIX, EM FX.
- Nigeria external buffer: reserves, import cover, FX spread, Eurobond spread.
- Policy calendars and forced flows.

Edge types on the graph (updated by docs/09 section 2):

- Identity or accounting: deterministic, e.g. BoP identity, Fisher relation. Not estimated.
- Causal: the effect of a well-defined intervention, with a claim card (treatment, contrast, time zero, design, adjustment set, positivity check, selection note). Rare and expensive.
- Association: estimated stable relationship with sign, lag, stability check, and a trial row. No causal claim. Renders dotted.
- Hypothesis: plausible but unproven. Shown as dashed and labelled.

Every edge shows its type and evidence. A graph full of unlabelled arrows is a diagram, not a model. "Empirical" is retired as a single label because it hid the difference between an association and an identified causal effect.

---

## 8. From variables to states

1. Compute features per variable: level, 1m and 3m change, 3m annualised momentum, percentile, z-score, breadth, contribution.
2. Show the distribution of history, not only the latest point. A percentile is meaningless without the distribution behind it.
3. Apply a documented rule per state. Each rule declares its kind: `rule` (deterministic) or `latent` (estimated regime). Example: inflation is Easing if 3m annualised core is below 12m core and breadth is falling; Sticky if momentum is flat and breadth is high; Rising if both rise.
4. A latent state reports a probability vector, the transition matrix, the expected duration, and the model version, not a single word. Only filtered (real-time) probabilities become state records. Smoothed probabilities are hindsight and stay in research views. See docs/09 section 3.
5. Show the rule and the inputs on click. The user must be able to disagree with the label.
6. Composite states come later. Do not hide weak components inside an index.
7. Backtest state labels only after the descriptive layer is trusted. The first goal is an honest map, not a strategy. Every rule test is logged in `rule_trial` before the result is seen, and past state reads use only data published by that date. See docs/09 sections 5 and 6.
8. A state read states its ragged edge and its provisional status. The ragged edge is the last observed period for each input at that date. A state scored on a post-break window shorter than 24 monthly observations is `provisional`. A rule that spans a structural break without a split fails validation. See docs/10 sections 4 and 8.
9. Edges climb a ladder with tests. `hypothesis` needs a falsifiable prediction; `association` needs a pre-registered trial, out-of-sample stability, and a multiplicity count; `causal` needs the claim card and the design tests. Edges can be demoted. See docs/04 section 3 and docs/10 section 8.3.

---

## 9. Open R&D questions

- Exact state rules and thresholds per dimension. Needs owner review and historical testing.
- Data availability and lag for Nigeria, especially parallel FX, FAAC, and state-level data.
- Which China property and credit series are reliable and free.
- Crypto registry: initial coin list, inclusion evidence, and data sources for fees, unlocks, and flows.
- Cocoa data access: ICCO and ICE licensing.
- How to treat revisions and vintages for series without ALFRED-style archives. Partly answered in docs/09 section 6: RTDSM covers about five US series; China and Nigeria keep own vintages from day one.
- Whether to show composite states at all, and if so, how to expose their components.
- Which tiles, if any, use an estimated regime instead of a rule. Proposal in docs/09: rules only in Stage 1, with one latent growth pilot as a research view.
- Nigeria post-break windows: 24 monthly observations is a proposal. Many Nigeria states will be provisional until enough post-2023 or post-rebasing data exist. See docs/10 section 4.
- Stablecoin leakage data: a source for the peer-to-peer naira premium is not verified. Context series only.
- Oil shock mix: which published decomposition to use as the reading, and how often it updates.
- Whether carry and earnings-yield reads join the US Market pricing tile in Stage 1. Closed: no (D38, 23 December 2026); the 15 series stay. The full curve set (3m, 2y, 5y, 30y) is D41, proposed, and would raise the count to 19.
- Curve regime thresholds: the window and the basis-point cutoffs that separate a steepener from a flattener are locked in Round 4.
