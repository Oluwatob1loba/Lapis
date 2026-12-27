# Route test v1, from the laptop

Checked 27 December 2026 from the Lagos laptop (Windows, Python urllib over the local proxy, then one curl check for the failed routes). Every address below was opened once. A sample of each successful body is saved in `research/samples/`. No adapter was written and no code outside `research/` was changed. In section 1 the size is full `Content-Length` when present, or `~` plus bytes read when the sample was capped; the date is `Last-Modified` when present, otherwise the HTTP response date.

**Summary: 70 addresses opened, 51 works (HTTP 200), 19 blocked. **

| Bucket | Count | What it means |
|---|---:|---|
| works | 51 | HTTP 200, body saved under `research/samples/` |
| blocked | 19 | timeout, proxy 502, HTTP 403/404/400/401, or empty body |
| changed | 0 | no route returned a different dataset or a new block on this day |
| terms | 10 owners | exact sentence recorded in section 4 |

## 1. Every opened address

| ID | Owner and route | Marker | Status | HTTP | Content type | Size | Date | Sample |
|---|---|---|---|---:|---|---|---|---|
| C-U01 | NBS China SDDS history | R (page); U (files) | works | 200 | text/html | 1.04 MB | Sun, 27 Dec 2026 18:49:13 UTC | research/samples/C-U01_www.stats.gov.cn.html |
| C-U02 | NBS China summary | R | works | 200 | text/html | ~325.4 KB | Sun, 27 Dec 2026 18:49:20 UTC | research/samples/C-U02_www.stats.gov.cn.html |
| C-U03 | NBS China new platform notice | U (not readable) | blocked | 404 | text/html | ~555 B | Sun, 27 Dec 2026 18:49:25 UTC | research/samples/C-U03_www.stats.gov.cn.html |
| C-U04 | PBoC English statistics index | R (index); U (2019/2020 tables, rates, LPR) | works | 200 | text/html | 120.1 KB | Tue, 22 Dec 2026 03:02:26 UTC | research/samples/C-U04_www.pbc.gov.cn.html |
| C-U05 | PBoC 2019 TSF lead | U | works | 200 | text/html | 29.0 KB | Wed, 10 Dec 2025 02:15:51 UTC | research/samples/C-U05_www.pbc.gov.cn.html |
| C-U06 | PBoC 2018 TSF lead | U | blocked | 403 | - | - | - | HTTP 403 |
| C-U07 | PBoC 2019 PDF form | U | works | 200 | application/pdf | 126.2 KB | Tue, 04 Nov 2025 07:54:21 UTC | research/samples/C-U07_camlmac.pbc.gov.cn.pdf |
| C-U08 | PBoC 2020 PDF form | U | works | 200 | application/pdf | 116.1 KB | Fri, 14 Nov 2025 08:25:15 UTC | research/samples/C-U08_www.pbc.gov.cn.pdf |
| C-U09 | PBoC 2021 TSF table | R | works | 200 | text/html | 61.2 KB | Wed, 05 Nov 2025 01:59:33 UTC | research/samples/C-U09_www.pbc.gov.cn.html |
| C-U10 | SAFE English index | R (index); U (spreadsheets, bank settlement) | works | 200 | text/html | 52.2 KB | Fri, 25 Dec 2026 08:30:02 UTC | research/samples/C-U10_www.safe.gov.cn.html |
| C-U11 | BIS bulk download | U (CSV) | works | 200 | text/html | 288.3 KB | Sun, 27 Dec 2026 18:49:46 UTC | research/samples/C-U11_data.bis.org.html |
| C-U12 | BIS statistics legal | terms | works | 200 | text/html | 339.5 KB | Sun, 27 Dec 2026 18:49:35 UTC | research/samples/C-U12_data.bis.org.html |
| C-U13 | SF Fed China CAT | U (CSV) | works | 200 | text/html | ~114.9 KB | Sun, 27 Dec 2026 18:49:52 UTC | research/samples/C-U13_www.frbsf.org.html |
| C-U14 | CFETS closing yield curves | terms not read | works | 200 | text/html | 65.0 KB | Sat, 25 Jul 2026 10:52:10 UTC | research/samples/C-U14_www.chinamoney.com.cn.html |
| C-U15 | CFETS central parity | R | works | 200 | text/html | 20.5 KB | Tue, 02 Jan 2024 01:56:24 UTC | research/samples/C-U15_www.chinamoney.com.cn.html |
| C-U16 | NBS China English home | terms | works | 200 | text/html | ~24.7 KB | Sun, 27 Dec 2026 18:49:57 UTC | research/samples/C-U16_www.stats.gov.cn.html |
| N-U01 | NBS Nigeria home | R headline; U files | blocked | - | - | - | - | TimeoutError: The read operation timed out |
| N-U02 | NBS microdata CPI rebasing | U (PDF unreadable) | works | 200 | text/html | ~63.3 KB | Sun, 27 Dec 2026 18:50:29 UTC | research/samples/N-U02_microdata.nigerianstat.gov.ng.html |
| N-U03 | CBN statistics database metadata | U | blocked | - | - | - | - | URLError: <urlopen error Tunnel connection failed: 502 Bad Gateway> |
| N-U04 | CBN statistics database home | U | blocked | - | - | - | - | URLError: <urlopen error Tunnel connection failed: 502 Bad Gateway> |
| N-U05 | CBN quarterly bulletin contents | R titles; U files | works | 200 | application/pdf | 529.3 KB | Fri, 14 Aug 2026 08:42:50 UTC | research/samples/N-U05_www.cbn.gov.ng.pdf |
| N-U06 | CBN exchange rates | R page; U table | works | 200 | text/html | ~14.2 KB | Wed, 07 Oct 2026 16:14:09 UTC | research/samples/N-U06_www.cbn.gov.ng.html |
| N-U07 | CBN money market indicators | U (interbank, bills) | works | 200 | text/html | ~14.0 KB | Wed, 23 Apr 2025 16:03:47 UTC | research/samples/N-U07_www.cbn.gov.ng.html |
| N-U08 | CBN data and statistics index | R | works | 200 | text/html | ~16.2 KB | Tue, 14 Apr 2026 20:31:09 UTC | research/samples/N-U08_www.cbn.gov.ng.html |
| N-U09 | DMO bond auction results | R list; U files | blocked | - | - | - | - | URLError: <urlopen error Tunnel connection failed: 502 Bad Gateway> |
| N-U10 | DMO total public debt | R list; U files | blocked | - | - | - | - | URLError: <urlopen error Tunnel connection failed: 502 Bad Gateway> |
| N-U11 | Nigeria IMF summary page | tried, no answer | blocked | 403 | - | - | - | HTTP 403 |
| N-U12 | FMDQ monthly report | terms not read | works | 200 | application/pdf | 980.3 KB | Sun, 27 Dec 2026 18:51:15 UTC | research/samples/N-U12_fmdqgroup.com.pdf |
| N-U13 | NGX terms and conditions | R closed | works | 200 | text/html | ~405.9 KB | Sun, 27 Dec 2026 18:51:20 UTC | research/samples/N-U13_ngxgroup.com.html |
| N-U14 | CBN rates home | terms | works | 200 | text/html | ~34.7 KB | Fri, 27 Nov 2026 22:40:11 UTC | research/samples/N-U14_www.cbn.gov.ng.html |
| G-U01 | CFTC COT | U from laptop | works | 200 | text/html | ~83.7 KB | Thu, 24 Dec 2026 18:44:05 UTC | research/samples/G-U01_www.cftc.gov.html |
| G-U02 | EIA weekly stocks | R old copy; U live | blocked | 403 | text/html | ~431 B | Sun, 27 Dec 2026 18:51:24 UTC | research/samples/G-U02_www.eia.gov.html |
| G-U03 | EIA STEO global oil | R | blocked | 403 | text/html | ~418 B | Sun, 27 Dec 2026 18:51:24 UTC | research/samples/G-U03_www.eia.gov.html |
| G-U04 | EIA futures prices | R ended 2024 | blocked | 403 | text/html | ~420 B | Sun, 27 Dec 2026 18:51:25 UTC | research/samples/G-U04_www.eia.gov.html |
| G-U05 | World Bank commodity markets | R; XLSX link seen | works | 200 | text/html | ~55.2 KB | Tue, 22 Dec 2026 01:58:41 UTC | research/samples/G-U05_www.worldbank.org.html |
| G-U06 | JODI oil downloads | R | works | 200 | text/html | 31.9 KB | Sun, 27 Dec 2026 18:51:27 UTC | research/samples/G-U06_jodidata.org.html |
| G-U07 | Baker Hughes rig count FAQ | terms | blocked | 403 | text/html | ~400 B | Sun, 27 Dec 2026 18:51:29 UTC | research/samples/G-U07_rigcount.bakerhughes.com.html |
| G-U08 | Baumeister Hamilton datasets | R; terms OPEN | works | 200 | text/html | ~133.2 KB | Sun, 27 Dec 2026 18:51:30 UTC | research/samples/G-U08_sites.google.com.html |
| G-U09 | NOAA RONI | R | blocked | 403 | - | - | - | HTTP 403 |
| G-U10 | Cote d'Ivoire farm price | title only | works | 200 | text/html | ~280.3 KB | Sun, 27 Dec 2026 18:51:33 UTC | research/samples/G-U10_www.esmmagazine.com.html |
| G-U11 | StoneX cocoa grindings | R secondary; terms | blocked | 403 | text/html | ~5.5 KB | Sun, 27 Dec 2026 18:51:35 UTC | research/samples/G-U11_www.stonex.com.html |
| A-U01 | Coin Metrics community data | R docs; U live interface | works | 200 | text/html | ~186.0 KB | Sat, 26 Dec 2026 06:32:15 UTC | research/samples/A-U01_kb.talostrading.com.html |
| A-U02 | Coin Metrics API base | U | blocked | 404 | text/plain | ~36 B | Sun, 27 Dec 2026 18:51:37 UTC | research/samples/A-U02_api.coinmetrics.io.json |
| A-U03 | CoinGecko pricing | R | works | 200 | text/markdown | ~35.6 KB | Sun, 27 Dec 2026 18:51:40 UTC | research/samples/A-U03_www.coingecko.com.bin |
| A-U04 | DefiLlama docs | R | works | 200 | text/plain | 12.4 KB | Sun, 27 Dec 2026 18:51:41 UTC | research/samples/A-U04_api-docs.defillama.com.txt |
| A-U05 | stablecoins.llama.fi | U | blocked | 404 | text/html | ~139 B | Sun, 27 Dec 2026 18:51:42 UTC | research/samples/A-U05_stablecoins.llama.fi.html |
| A-U06 | SEC EDGAR access | R | blocked | 403 | text/html | ~1.9 KB | Sun, 27 Dec 2026 18:51:44 UTC | research/samples/A-U06_www.sec.gov.html |
| A-U07 | French data library | R | works | 200 | text/html | 240.8 KB | Mon, 14 Dec 2026 15:43:26 UTC | research/samples/A-U07_mba.tuck.dartmouth.edu.html |
| US-U01 | Philadelphia Fed RTDSM | R; exact day OPEN | works | 200 | text/html | 43.5 KB | Sun, 27 Dec 2026 18:51:49 UTC | research/samples/US-U01_www.philadelphiafed.org.html |
| US-U02 | Philadelphia Fed RTDSM use terms | R | works | 200 | text/html | ~48.1 KB | Sun, 27 Dec 2026 18:51:49 UTC | research/samples/US-U02_www.philadelphiafed.org.html |
| US-U03 | Fed G.17 current | XML path OPEN | works | 200 | text/html | ~115.9 KB | Wed, 16 Dec 2026 14:15:14 UTC | research/samples/US-U03_www.federalreserve.gov.html |
| US-U04 | Census US imports from China | OPEN | works | 200 | text/html | ~212.8 KB | Tue, 22 Dec 2026 15:12:01 UTC | research/samples/US-U04_www.census.gov.html |
| C-F01 | SF Fed China CAT CSV | U (CSV) | works | 200 | text/csv | 3.1 KB | Thu, 24 Dec 2026 18:00:12 UTC | research/samples/C-F01_www.frbsf.org.csv |
| C-F02 | SF Fed China CAT XLSX | U (XLSX) | works | 200 | application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | 162.6 KB | Thu, 24 Dec 2026 18:00:12 UTC | research/samples/C-F02_www.frbsf.org.zip |
| C-F03 | BIS bulk total credit CSV zip | U (CSV) | works | 200 | application/zip | 1.74 MB | Tue, 22 Dec 2026 16:13:25 UTC | research/samples/C-F03_data.bis.org.zip |
| C-F04 | SAFE Data and Statistics index | U (spreadsheets) | works | 200 | text/html | 29.6 KB | Fri, 25 Dec 2026 17:04:20 UTC | research/samples/C-F04_www.safe.gov.cn.html |
| C-F05 | NBS China SDDS property history index | U (history) | works | 200 | text/html | 1.04 MB | Sun, 27 Dec 2026 18:52:54 UTC | research/samples/C-F05_www.stats.gov.cn.html |
| C-F06 | PBoC 2019 TSF flow table | U | works | 200 | text/html | 29.0 KB | Wed, 10 Dec 2025 02:15:51 UTC | research/samples/C-F06_www.pbc.gov.cn.html |
| C-F07 | CFETS yield curve terms | terms not read | works | 200 | text/html | 65.0 KB | Sat, 25 Jul 2026 10:52:10 UTC | research/samples/C-F07_www.chinamoney.com.cn.html |
| G-F01 | World Bank Pink Sheet historical XLSX | R link seen; U from laptop | works | 200 | application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | ~574.8 KB | Wed, 02 Dec 2026 20:08:47 UTC | research/samples/G-F01_thedocs.worldbank.org.zip |
| G-F02 | World Bank Pink Sheet December 2026 PDF | R link seen; U from laptop | works | 200 | application/pdf | ~255.1 KB | Wed, 02 Dec 2026 20:27:34 UTC | research/samples/G-F02_thedocs.worldbank.org.pdf |
| G-F03 | CFTC COT historical compressed | U from laptop | works | 200 | text/html | ~79.0 KB | Thu, 24 Dec 2026 18:47:20 UTC | research/samples/G-F03_www.cftc.gov.html |
| N-F01 | CBN quarterly bulletin full PDF | R titles; U files | works | 200 | application/pdf | 529.3 KB | Fri, 14 Aug 2026 08:42:50 UTC | research/samples/N-F01_www.cbn.gov.ng.pdf |
| N-F02 | FMDQ monthly report full PDF | terms not read | works | 200 | application/pdf | 980.3 KB | Sun, 27 Dec 2026 18:53:33 UTC | research/samples/N-F02_fmdqgroup.com.pdf |
| A-F01 | Coin Metrics community API data | U | blocked | 400 | application/json | ~88 B | Sun, 27 Dec 2026 18:53:37 UTC | research/samples/A-F01_api.coinmetrics.io.json |
| A-F02 | DefiLlama stablecoins host | U | works | 200 | application/json | ~601.1 KB | Sun, 27 Dec 2026 17:45:22 UTC | research/samples/A-F02_stablecoins.llama.fi.json |
| C-T01 | NBS China Terms of Service | terms | works | 200 | text/html | ~16.0 KB | Sun, 27 Dec 2026 18:55:27 UTC | research/samples/C-T01_www.stats.gov.cn.html |
| G-T01 | World Bank terms of use for datasets | terms | works | 200 | text/html | ~45.8 KB | Wed, 18 Nov 2026 06:40:29 UTC | research/samples/G-T01_www.worldbank.org.html |
| US-F01 | Fed G.17 XML zip | XML path OPEN | works | 200 | application/x-zip-compressed | 8.23 MB | Wed, 16 Dec 2026 14:15:20 UTC | research/samples/US-F01_www.federalreserve.gov.zip |
| A-F03 | Coin Metrics community API corrected | U | blocked | 401 | application/json | ~88 B | Sun, 27 Dec 2026 18:55:30 UTC | research/samples/A-F03_api.coinmetrics.io.json |

### Notes on the blocked routes

- `N-U01` NBS Nigeria home: read timeout after 30 s; curl returned `000` with 0 bytes. Same result on both clients.
- `N-U03`, `N-U04` CBN statistics database, `N-U09`, `N-U10` DMO: proxy tunnel `502 Bad Gateway`; curl returned `000`. Same as the pack's earlier no-answer note.
- `G-U02`, `G-U03`, `G-U04` EIA and `G-U09` NOAA: HTTP 403 from urllib; curl returned `200` with `0` bytes after the CONNECT tunnel. Body still not readable.
- `G-U07` Baker Hughes, `G-U11` StoneX, `A-U06` SEC EDGAR, `N-U11` IMF Nigeria summary: HTTP 403.
- `C-U03` NBS China new platform notice: HTTP 404 at the address recorded in `10_SOURCES.md` S-38.
- `C-U06` PBoC 2018 flow lead over http: HTTP 403. The https lead `C-U05` (2019) opened 200.
- `A-U02` bare `api.coinmetrics.io/v4` and `A-U05` bare `stablecoins.llama.fi`: HTTP 404 at the bare base address. The full host `A-F02` opened 200.
- `A-F01` Coin Metrics API with `pagesize`: HTTP 400 `Unsupported parameter 'pagesize'`. Corrected to `page_size` (`A-F03`): HTTP 401 `Unauthorized` on community endpoints, so the live metric names are not confirmed.
- `N-F02` FMDQ monthly report opened 200 (1,003,876 bytes); the `PUBLIC` label is printed on the FX turnover block, but there is no reuse terms page in the PDF.
- `C-T01` NBS China Terms of Service opened 200 but renders a login and sign-up page, not readable terms text.
- `C-U07` and `C-U08` (PBoC flow PDFs from S-135 and S-136) opened 200 and show the monthly aggregate financing table in 100 million yuan, but their rows begin at 2023, so they do not supply the 2019 and 2020 tables.

## 2. Works

The full list is in section 1. The material results for the build are:

- **China official history:** NBS SDDS history page 1,093,746 bytes, NBS summary page 333,183 bytes, NBS English home 25,268 bytes. Both NBS pages carry CPI, PPI, industrial production, unemployment, GDP and sector/money/reserve/trade tables.
- **China credit:** PBoC English statistics index 122,952 bytes; 2019 flow table 29,656 bytes; 2021 flow table 62,621 bytes; two PBoC aggregate financing flow PDFs opened 200 (129,212 and 118,922 bytes, 100 million yuan monthly columns).
- **China external and independent:** SAFE English index 53,476 bytes and Data and Statistics index 30,271 bytes; BIS bulk download page 295,240 bytes and `WS_TC_csv_flat.zip` 1,823,953 bytes (one CSV inside); SF Fed China CAT page 117,608 bytes plus chart CSV 3,199 bytes and XLSX 166,506 bytes.
- **China rates:** CFETS closing yield curve page 66,542 bytes and central parity page 21,006 bytes; no terms sentence on either page.
- **Nigeria:** NBS microdata CPI rebasing catalog entry 64,817 bytes; CBN quarterly bulletin contents and narratives PDF 541,958 bytes (17 pages); CBN exchange rates 14,582 bytes, money market indicators 14,345 bytes, CBN home 35,533 bytes; NGX terms 415,643 bytes; FMDQ PDF 1,003,876 bytes.
- **Commodities:** CFTC COT 85,662 bytes and historical compressed 80,896 bytes; World Bank commodity markets 56,556 bytes, historical Pink Sheet XLSX 588,632 bytes, December 2026 Pink Sheet PDF 261,183 bytes; JODI downloads 32,660 bytes; Baumeister-Hamilton datasets 136,423 bytes; Cote d'Ivoire farm price notice 286,996 bytes.
- **Assets:** Coin Metrics community docs 190,459 bytes; CoinGecko pricing markdown 36,449 bytes; DefiLlama docs 12,714 bytes and stablecoins JSON 615,567 bytes; French data library 246,586 bytes.
- **US open paths:** Philadelphia Fed RTDSM 44,500 bytes and use terms 49,293 bytes; Fed G.17 page 118,709 bytes and `FRB_g17_xml.zip` 200; Census trade in goods with China 217,945 bytes.

## 3. Blocked

The full list is in section 1. Effect on the build: no proxy, no number from memory, and no stored value from a refused route. Every refused route becomes a gap row with its reason.

## 4. Terms: the sentence that applies

| Owner | Sentence from the page read on 27 December 2026 | Effect on Lapis |
|---|---|---|
| BIS (`C-U12`) | "The use of the statistics is unrestricted, provided that: if the statistics are reproduced, the BIS must be cited in your publication or product as the source of the statistics" | `attribution`, cite BIS |
| World Bank (`G-T01`) | "The foregoing limited license rights are conditioned upon your providing proper attribution to The World Bank Group, including the relevant member institution(s), the individual author(s) of the work, if any, and any third party content providers" | `attribution`, cite World Bank |
| Coin Metrics (`A-U01`) | "Coin Metrics Community Data Available to the community under the Creative Commons license" linking CC BY-NC 4.0; "API key is not required when accessing community endpoints" | `attribution`, non-commercial; live API 401 so metric names unconfirmed |
| CoinGecko (`A-U03`) | "Demo — $0/month ... 10k call credits/month ... Daily historical data: 1 year ... Attribution required" | `attribution`, price cross-check only |
| DefiLlama (`A-U04`) | "DefiLlama provides free, open-source DeFi analytics data ... Use the free hosts only when there is no key" | no reuse terms sentence; default deny holds |
| French data library (`A-U07`) | "We do not allow redistribution of the data in any form, including in software that is distributed" | `local_only`, charts and statistics only |
| Philadelphia Fed (`US-U02`) | "The content provided on this website may be used for informational, educational, and research purposes only. Some of the content on this website may be copyrighted. Permission to use such copyrighted material must be obtained from the owner." | `local_only`, no redistribution of RTDSM data |
| NGX (`N-U13`) | "You shall not conduct any systematic or automated data collection activities (including scraping, data mining, data extraction and data harvesting) on or in relation to the Website without NGX Group's/its Affiliates' express written consent" | `closed`, no collection |
| Baker Hughes (`G-U07`) | terms page 403 from the laptop; `10_SOURCES.md` S-96 records "permits use with citation" | stays as recorded, not re-verified |
| NBS China, PBoC, NBS Nigeria, CBN, DMO, CFETS | no readable terms text on the pages opened (`C-T01` is a login page; `C-U14`, `C-U04`, `N-U14` show none; `N-U01`, `N-U03`, `N-U04`, `N-U09`, `N-U10` blocked) | `cited` recommendation not applied; default deny holds |

## 5. Every U becomes R or a gap reason

| U marker in files 05, 06, 07 | Resolution | Evidence |
|---|---|---|
| PBoC TSF flow tables 2019 and 2020 (`05` A2) | R for index and PDF table format; gap for 2019/2020 rows | C-U04 index 200; C-U05 2019 lead 200; C-U07 and C-U08 PBoC flow PDFs 200 but rows begin 2023; C-U06 2018 http lead 403 |
| SAFE spreadsheets: reserves, BoP, bank settlement (`05` A2, B/External) | R for index; gap for spreadsheets | C-U10 200, C-F04 200; no spreadsheet file body opened; bank settlement stays a gap reason in step 15 |
| BIS CSV: credit to GDP, credit gap, property prices (`05` A2, A/Policy, A/Property) | R | C-U11 200; C-F03 `WS_TC_csv_flat.zip` 200, 1 CSV inside; attribution confirmed at C-U12 |
| San Francisco Fed China CAT CSV (`05` A2, A/Growth) | R | C-U13 200; C-F01 CSV 3,199 bytes 200; C-F02 XLSX 166,506 bytes 200 |
| CFETS government curve and terms (`05` A2, A/Market) | R for page; gap for terms | C-U14 200, C-U15 200, no terms sentence; OPEN-R07 default stays: leg missing, press source named |
| China policy rate and LPR routes (`05` A/Policy) | R for index; gap for history | C-U04 200; no downloadable rate history file opened; press values remain P |
| China property history (`05` A/Property) | gap | C-U01 R for current-month releases; C-U03 404; new platform not readable; default OPEN-W05: score the city share only |
| China real residential prices, BIS (`05` A/Property) | R for BIS route; gap for value | C-U11 and C-F03 200; quarterly property price series not isolated in this test |
| NBS Nigeria files, CPI m/m, energy and transport divisions (`05` B/Inflation, `07` 6.3) | gap | N-U01 timeout 30 s, curl 000; N-U02 200 catalog entry but PDF unreadable; OPEN-R08 and OPEN-W01 defaults |
| CBN statistics database download form and terms (`05` B1, `07` 6.3) | gap | N-U03 and N-U04 proxy 502; curl 000; OPEN-W03 default |
| CBN bulletin data tables: reserves, transfers, debt service, equities (`05` B/External, B/Fiscal, B/Market, `07` 6.3) | R for contents; gap for data and terms | N-U05 and N-F01 200 PDF, 17 pages, table titles only (A.12 equities listed, no data); OPEN-R10 answer below |
| CBN exchange rate table (`05` B/External) | R for page; gap for table | N-U06 200, 14,582 bytes; table loads by script, no values in the saved body |
| CBN interbank and bill rates, money and private credit (`05` B/Policy) | gap | N-U07 200, 14,345 bytes; table loads by script; N-U03/N-U04 blocked |
| DMO bond auction files and debt files (`05` B/Market, B/Fiscal, `07` 6.3) | gap | N-U09 and N-U10 proxy 502; curl 000; lists stay at R from the pack |
| IMF Nigeria summary page (`10_SOURCES` S-130) | gap | N-U11 403; same as pack record |
| FMDQ daily curve terms (`05` B/Market) | gap | N-U12 and N-F02 200 PDF, `PUBLIC` label on FX turnover, no reuse terms sentence |
| CFTC COT large trader positions (`06` Cocoa) | R | G-U01 200, 85,662 bytes; G-F03 historical compressed 80,896 bytes 200 |
| EIA weekly stocks and outlook tables (`06` Oil, `07` 6.4) | gap | G-U02, G-U03, G-U04 403; curl 200 with 0 bytes; OPEN-W07 default |
| World Bank Pink Sheet XLSX (`06` Oil, Cocoa) | R | G-U05 200; G-F01 historical XLSX 588,632 bytes 200; G-F02 December 2026 PDF 261,183 bytes 200 |
| JODI, Baker Hughes, NOAA, Baumeister-Hamilton, Cote d'Ivoire notice | R for JODI, NOAA lead, Baumeister-Hamilton and Cote d'Ivoire; gap for Baker Hughes and NOAA body | G-U06 200, G-U08 200, G-U10 200; G-U07 403, G-U09 403; G-U11 403 |
| Coin Metrics live interface and metric names (`06` Assets, `07` 6.4) | R for docs; gap for live names | A-U01 200 docs; A-F01 400, A-F03 401; OPEN-W08 default |
| DefiLlama stablecoins host (`06` Assets) | R for host; gap for terms | A-U04 200, A-F02 200 JSON 615,567 bytes; no terms sentence; OPEN-W09 default |
| US: RTDSM exact vintage day, Fed G.17 XML path, Census imports from China | R | US-U01 200, US-F01 200 zip, US-U04 200 data table |

## 6. OPEN answers and defaults

| Id | Answer or default from this test |
|---|---|
| OPEN-R06 | **Answered, R.** China's official pages open from the laptop: NBS SDDS history, NBS summary, PBoC index and flow tables, SAFE index, BIS CSV zip, SF Fed CAT CSV and XLSX, CFETS page. No adapter in step 6. |
| OPEN-R08 | **Default stands: transcribe.** NBS Nigeria home timed out and curl got 000; CBN statistics database and DMO files returned proxy 502. CBN bulletin contents PDF, CBN exchange rates and money market indicator pages opened 200, so bulletin tables become the working lead for step 17, else transcribe. |
| OPEN-R10 | **Answered, no.** CBN 2026Q1 bulletin contents lists `Table A.12: Stocks Market Statistics - Equities Only`, but the opened PDF is contents and narratives only (17 pages), names no index, and carries no reuse terms. Default stands: the NGX leg stays missing. |
| OPEN-W01 | **Default stands: rates without contributions.** NBS microdata catalog entry opened 200; attached CPI rebasing PDF remains unreadable as text; NBS home timed out. |
| OPEN-W02 | **Default stands: leg missing.** No U-marked NY Fed survey file address appears in files 05 to 07; nothing was opened for it in this test. |
| OPEN-W03 | **Default stands: bulletin tables, else transcribe.** `statistics.cbn.gov.ng` and `/shop/meta-data` returned proxy 502 on both clients; no download form or terms were seen. |
| OPEN-W05 | **Default stands: score the city share only.** NBS property history is available only in current monthly releases in this test; the new platform notice address returned 404. |
| OPEN-W06 | **Answered, R.** Census `Trade in Goods with China` opened 200 with monthly US exports, imports and balance in million USD, nominal NSA, years 1989 to 2026 (January 2026 imports USD 21,057.9 mn). The seventh China pair can be supplied from an official route; its threshold is fixed in step 15 from stored data. |
| OPEN-W07 | **Default stands: 5% and 0.5, marked round numbers.** EIA STEO and weekly stocks returned 403 from the laptop; curl got 200 with 0 bytes. World Bank Pink Sheet historical XLSX and December 2026 PDF opened 200 as the oil and cocoa cross-check. |
| OPEN-W08 | **Default stands: CoinGecko price only; other legs missing.** Coin Metrics docs opened 200 with CC BY-NC 4.0 and 10 requests per 6 seconds, but the live community API returned 400 on `pagesize` and 401 on the corrected `page_size` query. |
| OPEN-W09 | **Default stands: not shown.** DefiLlama docs and `stablecoins.llama.fi` opened 200; no reuse terms sentence appears on either. |
| OPEN-W10 | **Default stays as set in section 7 (deny until terms are read).** BIS, World Bank, Coin Metrics, CoinGecko, Philadelphia Fed and NGX terms were read and recorded in section 4. NBS China terms page is a login page; PBoC, CBN and CFETS show no terms; NBS Nigeria and DMO did not answer. |
| OPEN-R02, bonus | **Answered.** RTDSM page says "All data are updated at the end of each month" and shows the current vintage as `27 Nov '26`, so use the printed vintage date on the page, not the calendar month end. |
| OPEN-R11, bonus | **Default stands: link only.** Baumeister-Hamilton datasets page opened 200 (136,423 bytes) and shows next update 31 December 2026; no reuse terms sentence on the page. |

## 7. Changed

No route changed its content or address on this day. Two addresses in `10_SOURCES.md` are stale: `S-38` returns 404, and the bare `https://api.coinmetrics.io/v4` and `https://stablecoins.llama.fi` bases return 404 while their full paths work. One new path is confirmed: `https://www.federalreserve.gov/releases/g17/data/FRB_g17_xml.zip` (200).

## 8. Samples

`research/samples/` holds 62 saved bodies from this test. Each is named by route id and host, with the extension inferred from the content type. The full response metadata is in `.scratch/step6/results.json`, `results_pass2.json` and `results_pass3.json`, which are not part of the step 6 deliverable.

Generated 2026-12-27 18:56 UTC.
