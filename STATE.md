# Lapis state

Date: 29 December 2026.

Lapis has 40 routes: the board, four place homes, 27 object pages and eight reference pages, plus five redirects. Two object pages carry stored figures, the US rate complex and US inflation. The other 25 show their map, the eight questions, their planned legs and their build step, and read "Not built".

## Built and true on disk

- **Shared library**: `config/library/nodes.toml` (123 boxes), `links.toml` (186 links), `pairs_breaks.toml` (7 China pairs, 6 Nigeria breaks), exported to `site/public/data/library.json`. All 27 maps render before figures exist.
- **Board**: three places by five state tiles. The US row is live, China and Nigeria read "Not built". Hover or focus on a cell fills a side card with the box at the head of that page; a click opens the page. Below: the four strip objects, the other objects, what came out and what is due.
- **Homes**: the map component, one box per object page in that place plus the outside boxes that feed it (US 1, China 3, Nigeria 3, commodities and crypto 4), then the table of three questions.
- **US rate complex**: 40 of 41 legs present; credit spreads is the one named gap. TIC foreign holdings from October 2026, pre-2020 `mfhhis01` kept as a separate closed series with a break marker, Fed holdings of Treasuries from H.4.1, auctions in three groups. Frozen rule `US.R1.RATES`.
- **US inflation**: 13 of 16 legs present, 3 named gaps, the October 2025 gap shown as a gap. Frozen rule `US.V2.INFLATION`.
- **Engines**: What-if lab, Curve through ten years, Split, Time and revisions, Rules, Links, Data. Engine figures load only when a tab needs them, so the first load stays under 300 KB on every route type.
- **Links across the desk**: the whole-desk map (27 pages, 83 links between 68 pairs of pages) and every one of the 186 links with its claim card where one exists.
- **Look and feel**: every blue is a soft, mildly warm lapis (deep lapis header and map band, lapis tint for the engine band, soft lapis for what can be touched). Lime marks what is touched now; green is a second chart line only. Archivo is bundled with its licence; text never goes below 13 px. On a phone the map scrolls inside its own frame, tables stack, buttons are at least 44 px high. A dark theme follows the system setting. Every page footer states that no claim is laid to third-party figures, source text or research material.
- **Data**: 93 series in `config/series/US.toml`. Records from 2010 to 24 December 2026. RTDSM vintages (5,564 change-only rows) are stored locally with `license='local_only'`; replay is vintage-first for past labels and latest-vintage for the live read. DOL national initial claims history (1967 to 2026, 3,126 rows) is stored. Fed primary H.4.1, H.10, DOL claims and TIC routes run in parallel with the convenience reads; `redistributable` stays false until seven clean days agree.
- **Frozen rules**: ten rule hashes are checked at every test run: `US.T1` `f11864dc...`, `US.T2` `89bc4990...`, `US.T3` `0990aacd...`, `US.T4` `bf859848...`, `US.T5` `04db2a69...`, `US.R1` `0424e71f...`, `US.V1` `252f3df9...`, `US.V2` `84aafb35...`, `US.V4` `4832e6ce...`, `US.V5` `e01eda0a...`. `US.V3.POLICY` has no rule.
- **Tests**: 128 Python tests pass. `npm run build` is clean. Zero console errors on all routes at 1280 and 420 px, with no horizontal scroll. First load under 300 KB on every page type.

## Known gaps and next steps

- China, Nigeria, commodities and crypto: maps and page frames exist; figures and rules come next.
- US policy, growth, balance sheet, external and equity backdrop: data and rules exist (`US.V1`, `US.V4`, `US.V5` frozen); page layouts are not built yet.
- The BLS JSON API blocks keyless daily requests, so BLS series read flat files. Older JSON-adapter series need moving to flat files before a full fetch.
- RTDSM vintages are local only and are not redistributed.
- Cocoa data stays citation-only.
- A box or a link that reads wrong should be reported by page and box name.

No em dashes. No decisions log in this repository.
