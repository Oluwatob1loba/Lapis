# Source Access: Verified Facts

Status: Round 3 research memo, verified 22 December 2026. Labels: LIVE = endpoint hit from this machine on that date; DOC = read from official documentation; UNVERIFIED = not confirmed. Access limits and terms change; re-check before each stage.

---

## 1. United States

### FRED and ALFRED (St. Louis Fed)

- Base URL: `https://api.stlouisfed.org/fred/`. A v2 path exists since November 2025. [LIVE + DOC]
- Auth: free 32-character `api_key` from a FRED account. Missing key returns error 400. [LIVE]
- Rate limit: no published number. Terms reserve the right to impose limits. About 120 requests per minute is a community figure, not documentation. Design for 120 per minute with backoff. [DOC]
- Endpoints: `series/observations`, `series/vintagedates`, `release/dates`, `releases/dates`, `series/updates`. v2 adds `release/observations` for bulk whole-release history. [DOC]
- Vintages: same key, `realtime_start` and `realtime_end`, or `vintage_dates=` with `output_type` 1 to 4 (by realtime period, by vintage date all observations, new or revised only, initial release only). Up to 1,000 vintage dates per CSV or XLSX call, 2,000 for JSON or XML (450 for daily series at output type 2). [DOC]
- Formats: XML default, JSON, XLSX, zipped CSV. Observation values arrive as strings; handle `null` and `.` explicitly. [DOC]
- Licence: strict. Terms bar storing, caching, or archiving FRED content in any database, compilation, archive, or cache, wholesale downloading, and use in AI or ML training. Commercial use needs written consent. The notice "This product uses the FRED API but is not endorsed or certified by the Federal Reserve Bank of St. Louis." is required. Third-party copyrighted series need the owner's permission. [DOC]
- Consequence: FRED and ALFRED are discovery and live vintage replay only, never the system of record. See `docs/08_stack_and_build_plan.md` section 7.

### US Treasury

- Fiscal Data API: `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/`. No key, no registration, no published rate limit. GET only. JSON default, also XML and CSV. `page[size]` default 100. `filter=` supports eq, lt, lte, gt, gte, in. [LIVE + DOC]
- Routes: `/v2/accounting/od/debt_to_penny`, `/v1/accounting/dts/operating_cash_balance` (TGA), `/v1/accounting/dts/deposits_withdrawals_operating_cash`, `/v1/accounting/mts/mts_table_1`, `/v2/accounting/od/avg_interest_rates`, `/v1/accounting/od/auctions_query`. [LIVE]
- Auctions gotcha: announced but unaudited rows have null yield, bid-to-cover, and other fields. Filter on non-null accepted or bid-to-cover before use. [LIVE]
- Yield curve: `https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/2026/all?type=daily_treasury_yield_curve&field_tdr_date_value=2026&page&_format=csv`. Keyless CSV, 14 tenors from 1 month to 30 years. Pull on 22 Dec 2026: 19,793 bytes, latest row 21 Dec 2026, 10-year 5.02. [LIVE]
- Real curve: same pattern with `type=real_yield`. Also `daily_treasury_bill_rates` and `daily_treasury_long_term_rate`. [DOC]
- Vintages: none. Current-snapshot files; DTS is restated intra-month. [DOC]
- Licence: free without restriction for non-commercial or commercial use. [DOC]

### BLS and BEA

- BLS API v2: `https://api.bls.gov/publicAPI/v2/timeseries/data/`, POST JSON. No key works today. Unregistered limits: 25 queries per day, 25 series per query, 10 years per query. Registered: 500 queries per day, 50 series per query, 20 years per query. Both 50 requests per 10 seconds. Registration keys need yearly renewal. Series IDs are not enumerable via API. [LIVE + DOC]
- BLS gotcha: the October 2025 CPI observation returns value "-" with a footnote about the lapse in appropriations. Real holes exist; store as missing with footnote. [LIVE]
- BEA API: `https://apps.bea.gov/api/data/`, 36-character key required. Datasets include NIPA, NIPA underlying detail, fixed assets, ITA trade, regional, underlying detail. JSON default, XML optional. Numeric rate limit not published in reachable docs. Treat as modest use with backoff. [LIVE + DOC]
- BEA data is US government work; check the dataset copyright notice.

### Federal Reserve family

- Board Data Download Program is retiring. "Build Your Package" was removed in November 2026. Preformatted packages are removed 31 March 2027 and the DDP page on 1 July 2027. The Board points users to FRED and to XML zips on release pages. Do not hardcode DDP URLs. [DOC]
- H.4.1: weekly, Thursdays around 16:30 ET. Release page plus XML zip `https://www.federalreserve.gov/releases/h41/data/FRB_h41_xml.zip` returned 200. FRED release 20 mirrors it. [LIVE + DOC]
- H.8: weekly Thursday, XML zip on release page. [DOC]
- SEP: PDF and HTML only, no API. Up to four per year. [DOC]
- SLOOS: quarterly PDF with tables; no API. [DOC]
- NY Fed ACM term premium: `https://www.newyorkfed.org/medialibrary/media/research/data_indicators/ACMTermPremium.xls`, keyless, about 10.2 MB Excel, 200. Monthly and daily tenors plus decomposition. [LIVE]
- NY Fed markets API: keyless JSON with a revision indicator field. EFFR: `https://markets.newyorkfed.org/api/rates/unsecured/effr/last/3.json` (or `/search.json?startDate=&endDate=`), fields include effectiveDate, percentRate, percentiles, volumeInBillions, targetRateFrom and targetRateTo (the target band comes free), revisionIndicator. SOFR: `https://markets.newyorkfed.org/api/rates/secured/sofr/last/5.json`. ON RRP does not work on the secured-rate pattern (400); the working endpoints are `https://markets.newyorkfed.org/api/rp/reverserepo/all/results/lastTwoWeeks.json` and `https://markets.newyorkfed.org/api/rp/reverserepo/propositions/search.json?startDate=YYYY-MM-DD&endDate=YYYY-MM-DD`. RRP records include operation date, settlement date, submitted and accepted amounts, offering and award rates, and counterparty breakdowns. Amounts are in dollars, not billions: one record read 296000000, which is 296 million dollars. The familiar FRED series is in billions. Declare canonical units and run a plausibility check. `https://markets.newyorkfed.org/api/rates/all/latest.json` returns every published rate in one call, including SOFRAI averages. [LIVE]
- Chicago Fed NFCI: weekly, revised weekly. API paths tried returned 404. Use the Excel file on the current data page, or FRED for discovery. NFCI vintages are only recoverable via ALFRED. [LIVE 404, DOC]

### EIA and DBnomics

- EIA v2: `https://api.eia.gov/v2/`, free key by email, key in URL query only. Guidance: sustained under about 9,000 requests per hour, bursts under 5 per second. Max 5,000 rows per response; paginate with length and offset. Petroleum spot route `/v2/petroleum/pri/spt/data` with product facets such as EPCBRENT and EPCWTI. [DOC + third-party evidence]
- DBnomics: `https://api.db.nomics.world/v22/`, no key, JSON, v22.1.17 on check. [LIVE]
- DBnomics gotcha: FRED is no longer a provider (404). Providers include BEA, BLS, FED, EIA, ICE, IMF, WB, OECD, BIS, SAFE, NBS (China). ICE covers TTF gas only, no cocoa. DBnomics keeps past revisions in its own storage, but the series endpoint rejects vintage or revision parameters and there is no general per-series vintage query, so it is not an ALFRED substitute. It lags and is meant for focused queries, not bulk mirroring. Data carries the original provider's licence; each provider record exposes a `terms_of_use` URL, so the adapter needs a per-provider licence gate. [LIVE + DOC]

### CFTC, Census, DOL

- CFTC COT: Socrata at publicreporting.cftc.gov, dataset ids such as gpe5-46if and 6dca-aqww. Requests returned 403 from this network even with a browser user agent; keyless access unconfirmed. Bulk zips are the fallback. [LIVE 403, UNVERIFIED]
- Census: key now effectively mandatory. A missing key returned an HTML "Missing Key" page with HTTP 200. Plan on a key. [LIVE]
- DOL claims: `https://oui.doleta.gov/csv/ar539.csv`, keyless, 13.4 MB, full history from 15 February 1986, all states, weekly. Fixed 24-column schema. Latest restatement only; no vintages. It is state-level and not seasonally adjusted. The national seasonally adjusted headline is published only in the weekly PDF release `https://www.dol.gov/ui/data.pdf` (200, application/pdf, about 540 KB) and on the JS-instrumented HTML page `https://oui.doleta.gov/unemploy/claims.asp`, which carries no static table. No national CSV was found (`ar539n.csv`, `ar539_national.csv`, `r539cy.csv` all 404). Earlier 403 responses were transient, so treat 403 as retryable with backoff. For v0, claims uses FRED ICSA as `convenience_readonly`, derived state only. [LIVE]

---

## 2. Later modules (brief)

- China NBS: DBnomics mirrors it (provider NBS). Direct `data.stats.gov.cn` is an easyquery JSON POST, Chinese-first with partial English UI, unreliable from outside China. No key; terms unclear. [LIVE for DBnomics presence]
- PBOC: no API. Monthly financial statistics as HTML and PDF. Scrape only. [DOC]
- SAFE: DBnomics provider covers balance of payments, IIP, external debt, reserves. Best free machine route. [LIVE]
- China Customs: no API, Chinese only. [UNVERIFIED]
- ChinaBond: HTML and Excel, Chinese only, likely blocks foreign automated access. [UNVERIFIED]
- Nigeria CBN, NBS, DMO, NGX, FMDQ: Excel/PDF bulletins and releases; NGX and FMDQ have no free machine API and FMDQ gates some data behind registration. None in DBnomics today. Expect scrape-and-transcribe. Three pages were checked live on 22 December 2026 (below); the rest is untested. [LIVE for three pages, otherwise UNVERIFIED]
- Cocoa: ICCO publishes monthly reports and statistics as PDF/XLSX, no free API. ICE cocoa settlements are daily PDFs under internal-use licence. World Bank Pink Sheet monthly XLSX returned 200, keyless, monthly cocoa and crude averages, CC-BY style terms. [LIVE for Pink Sheet]
- Oil: EIA v2 spot routes; OPEC monthly report as PDF; Pink Sheet for monthly Brent, Dubai, WTI averages. [DOC + LIVE for Pink Sheet]

### Verified pages (22 December 2026)

- **World Bank Nigeria Development Update:** `https://www.worldbank.org/en/country/nigeria/publication/nigeria-development-update-ndu` returned 200. Describes the NDU as a biannual report series. Latest edition dated 8 October 2026; earlier entries include April 2026, October 2025, May 2025, October 2024, December 2023, June 2023, and earlier. Earlier series was the Nigeria Economic Report (2013 to 2015) and the Nigeria Biannual Economic Update (2017 to 2019). No machine API; HTML page with links to PDF reports. [LIVE]
- **CBN Monetary Policy Communiques:** `https://www.cbn.gov.ng/documents/mpc.html` returned 200. Lists communiques with PDF links and dates. 2026 entries: 308th meeting (23-24 November 2026, communique 165), 307th (21-22 September 2026, communique 164), 306th (20-21 July 2026, communique 163), 305th (19-20 May 2026, communique 162), 304th (24 February 2026, communique 161). Roughly six meetings a year. Archive depth older than 2026 not checked. [LIVE]
- **ICCO Quarterly Bulletin of Cocoa Statistics:** `https://www.icco.org/icco-documentation/quarterly-bulletin-of-cocoa-statistics/` returned 200. Published in February, May, August, and November. Data from 1960 onwards. Contains world production and grindings by region and country, stocks, ICCO composite prices in SDRs and US dollars, London and New York futures prices, and trade in beans, products, and chocolate. Free or subscription status not stated on the page. [LIVE]
- **NBS (Nigeria):** `https://www.nigerianstat.gov.ng/` and the Statistician-General's message returned 200. State that the rebasing of GDP and the CPI was completed in 2025. CPI base period 2024 = 100; the home page showed November 2026 inflation at 13.92 percent, core 11.49 percent, food 17.94 percent, and PMS at 1,596.25 naira. Secondary reports put the GDP base year at 2019 and 2024 nominal GDP at 372.8 trillion naira, about 35 percent above the old-base estimate. Verify against the NBS release before use. [LIVE page, GDP figures UNVERIFIED]

### Checks on 23 December 2026

- **CBN MPC page, second check:** still lists 2026 entries only (304th to 308th meetings, February to November 2026). No older communiques on this page. A long policy-rate history needs the CBN statistics database or annual reports. Default in D40: statistics database for history, this page for current-year text. [LIVE]
- **ICCO Quarterly Bulletin page, second check:** the page still does not state subscription status or terms of use. Default in D40: citation-only, never stored; cocoa price series from primary market or World Bank Pink Sheet routes. [LIVE, terms UNKNOWN]
- **NBS GDP rebasing:** the PDF the owner attached on 23 December 2026 was not found at the supplied path at that moment. Re-attached later the same day and read in full: NBS "Rebasing of Gross Domestic Product", 15 pages, text layer. Figures verified and absorbed in docs/10 section 4. Secondary reports matched (372.8 trillion naira, 35.4 percent, services 53.09 percent). [READ]
- **Global Flows link list:** parsed from `GLOBALFLOWS Links.docx` into `research/globalflows_links.md` and `research/globalflows_links.csv`. 474 URL entries, 394 unique links.

### Checks later on 23 December 2026 (Round 3.8)

- **Global Flows link crawl:** all 394 links attempted directly. 127 HTML pages returned 200 and were captured in full; 21 PDFs returned 200 (file identified, not text-mined); 233 returned HTTP 403 (SSRN 98, IMF 109, 26 others: ResearchGate, NBER, OUP, Wiley, CME, TradingView); 6 returned 404, 3 returned 202, 4 failed. OpenAlex resolved 191 of the blocked links to title, year, venue, authors, and citation count (SSRN 92 of 99, IMF 99 of 110); 108 had abstracts. Identified at least by title: 339 of 394 (86 percent). Per-link outcomes in `research/globalflows_resolved.csv`. [READ]
- **NBS rebasing PDF:** read in full. Base year 2019, nominal GDP 2019 to 2024, real growth, sector shares, top five activities, informal share 42.5 percent, 46-activity annex. [READ]
- **Giannone, Reichlin and Small, JME 55 (2008) 665-676:** read in full from `_JOURN~1.PDF`. Notes in docs/10 section 8.1. [READ]
- **Publisher blocks:** SSRN and IMF block automated access with 403 even with a browser user agent. OpenAlex is the working metadata route for both. Crossref returned 429 on the day; Semantic Scholar returned 404.

### Checks on 23 December 2026, afternoon (Stage 1 build and owner sources)

- **ICCO Publications Order Form 2026 (`Publications-order-form-2026.pdf`):** read in full, 3 pages (form plus Terms and Conditions). Quarterly Bulletin of Cocoa Statistics, Volume 52, 2026: four issues (February, May, August, November), Excel OR PDF OR printed, EUR 1,500 per year (language: English, French, Russian, or Spanish). Daily and monthly cocoa prices prior to the 2024/25 cocoa year: EUR 300. Monthly cocoa market report: EUR 300. All publications package: EUR 2,000. Customised data services (15 years): EUR 1,500. Prepayment required; order via icco.org/shop or statistics.section@icco.org. Terms: non-exclusive, non-transferable licence for internal and non-commercial analytical purposes only; no reproduction, distribution, resale, or making QBCS data available to third parties as part of a commercial product, database, or service; derived charts and analyses may be published with clear ICCO citation, and the Secretariat must be informed when ICCO data are used in a publication; up to 15 years of history; quarterly breakdown limited to at most two countries. [READ, terms VERIFIED]
- **Nairarates.ng (`https://nairarates.ng/`):** checked live. WordPress site (Breakdance theme, convertapro plugin) showing CBN, commercial bank, and black market rates for USD/NGN and other pairs. No terms of use page (the about page still carries template placeholder text), no stated data source or methodology per series, no documented API. Structured data on the USD/NGN page gives a CBN snapshot of NGN 1,379.119 dated 12 July 2026, so the displayed series is about five months stale as of this check. The Black Market link returns HTTP 404 at /black-market and /black-market/. The home ticker shows USD/NGN 1,377.931. [LIVE, not adopted as a source]
- **NY Fed ACM term premium file (`ACMTermPremium.xls`):** checked from the owner's download. Two sheets: ACM Monthly (787 rows) and ACM Daily (16,344 rows); columns DATE, ACMY01 to ACMY10 (yields), ACMTP01 to ACMTP10 (term premia), ACMRNY01 to ACMRNY10 (risk-neutral yields). Latest daily row 21 December 2026, ACMTP10 = 0.653 percent (10y term premium); monthly latest 30 November 2026, 0.630 percent. Free download, no API key, updated daily; the monthly sheet is the monthly average. [LIVE]
- **DOL weekly claims file (`https://oui.doleta.gov/unemploy/csv/ar539.csv`):** HTTP 200, 13.4 MB, 113,028 rows, 53 jurisdictions, state-level and not seasonally adjusted. Column c3 is initial claims and c8 is continued claims; the sum over jurisdictions for the week ending 5 December 2026 (reported 12 December) is 206,391 initial claims. No national row is included. A primary path for the claims level exists; the seasonally adjusted national headline is the open piece. [LIVE]

---

## 3. Crypto (later stage)

- CoinGecko: demo plan requires a key. Docs pages tried returned 404; community figures suggest about 30 calls per minute and 10,000 credits per month, with 5 to 15 calls per minute keyless. Re-check at signup. [UNVERIFIED]
- DefiLlama: `https://api.llama.fi/v2/chains` returned 200 with no key. Some free endpoints are being retired and pushed to a paid plan. Build a provider abstraction. [LIVE + DOC]

---

## 4. First 15 US series and the derived set

| # | Desk ID | Measure | Primary source | Channel | Board tile |
|---|---|---|---|---|---|
| 1 | `US.S1.GDP_REAL` | Real GDP, q/q annualized | BEA NIPA | earnings | Growth and slack |
| 2 | `US.S1.PAYROLLS` | Nonfarm payrolls, m/m change | BLS CES `CES0000000001` | earnings | Growth and slack |
| 3 | `US.S1.UNRATE` | Unemployment rate | BLS CPS `LNS14000000` | earnings | Growth and slack |
| 4 | `US.S2.CLAIMS` | Initial claims, weekly, national SA | FRED ICSA `convenience_readonly` (ephemeral); DOL weekly PDF optional later | earnings | Growth and slack |
| 5 | `US.S3.CPI_CORE` | Core CPI, y/y and 3m annualized | BLS CPI `CUSR0000SA0L1E` | discount_rate | Inflation |
| 6 | `US.S3.PCE_CORE` | Core PCE, y/y and 3m annualized | BEA PCE | discount_rate | Inflation |
| 7 | `US.S4.EFFR` | Effective fed funds rate | NY Fed markets API | discount_rate | Policy and liquidity |
| 8 | `US.S4.FED_ASSETS` | Fed total assets | Fed H.4.1 XML zip | risk_appetite | Policy and liquidity |
| 9 | `US.S4.ON_RRP` | Overnight reverse repo | NY Fed markets API | risk_appetite | Policy and liquidity |
| 10 | `US.S4.TGA` | Treasury General Account | Treasury Fiscal Data DTS | risk_appetite | Policy and liquidity |
| 11 | `US.S5.DOLLAR_BROAD` | Broad nominal dollar index | Fed H.10 | context | External |
| 12 | `US.S6.UST_10Y` | 10y nominal yield | Treasury daily yield curve CSV | discount_rate | Market pricing |
| 13 | `US.S6.UST_10Y_REAL` | 10y real yield | Treasury real yield curve CSV | discount_rate | Market pricing |
| 14 | `US.S6.BREAKEVEN_10Y` | 10y breakeven | Derived from 12 minus 13 | discount_rate | Market pricing |
| 15 | `US.S6.TERM_PREM_10Y` | 10y term premium | NY Fed ACM Excel | discount_rate | Market pricing |

Derived: net liquidity = Fed assets minus ON RRP minus TGA (`risk_appetite`); real policy gap = EFFR minus core PCE y/y (`discount_rate`). Later additions: industrial production, job openings, headline CPI, 2-year yield for curve slope, federal debt.

---

## 5. What was not verified

- FRED numeric rate limit: no published number; design for 120 per minute with backoff.
- BEA numeric rate limit: docs unreachable.
- CFTC keyless access: 403 from this network.
- CoinGecko demo limits: docs unreachable.
- All China and Nigeria sources: not tested live, except the four pages listed under "Verified pages" (World Bank NDU, CBN MPC, ICCO Quarterly Bulletin, NBS home page).
- Whether derived statistics from FRED values fall under the storage prohibition: the terms have no carve-out for derivative works, so this cannot be closed by reading the licence. The architecture closes the practical risk: 14 of the 15 US series have a primary-agency path (including the breakeven derived from Treasury files). The one exception is the national seasonally adjusted claims headline, which can fall back to FRED ICSA as an ephemeral `convenience_readonly` source with derived state only and no stored level.
- RRP endpoint and the DOL claims route have now been verified; results are in the Federal Reserve and DOL sections above.
