# US Rate Complex: Object Definition, Rule and Pre-registration

Status: pre-registered 24 December 2026, before the first evaluation. This is the first object page under `docs/00_problem_definition_v1.md` (D47, D49). It defines the object, its legs, the rule, the thresholds, the benchmark and the missing legs. The rule text and thresholds here are frozen at version 1.0. A change needs a new version and a new trial row.

---

## 1. The object

The US rate complex is the price of money in dollars across maturities and states of the world. It is not one yield. It has seven parts:

| Part | What it answers | Legs |
|---|---|---|
| Policy rate and expected path | Where policy is and where the market prices it going | EFFR; 2y minus EFFR; 1y1y, 2y1y and 5y5y forwards |
| Bill and front end | The near-term price of cash | 3m, 6m, 1y |
| Curve | The shape from the front end to 30 years | 2y, 3y, 5y, 7y, 10y, 20y, 30y; 2s10s, 3m10y, 5s30s; curvature 2s5s10s |
| Real yields | The price after expected inflation | 5y, 10y, 20y, 30y TIPS par yields |
| Breakevens and forward inflation | The market's inflation compensation | 5y, 10y, 20y, 30y breakevens; 5y5y forward breakeven |
| Term premium and risk-neutral yields | The long yield split into expected short rates and the premium | ACM term premia 2y, 5y, 10y; ACM risk-neutral yields 2y, 5y, 10y |
| Supply and demand | Who is buying the duration being issued | Auctions (2y, 10y, 30y): bid-to-cover, dealer share, indirect share; foreign holdings; Fed holdings |
| Cross-checks | What else should move with the complex | Broad dollar; credit spreads |

The 10-year yield is the anchor view inside the page, not the page. The page shows every leg, which are present, which are derived, which are missing and why.

## 2. Sources and status of each leg

| Leg | Source | Status |
|---|---|---|
| Nominal curve (3m, 6m, 1y, 2y, 3y, 5y, 7y, 10y, 20y, 30y) | US Treasury daily par yield curve, primary, stored | Present |
| Real curve (5y, 10y, 20y, 30y) | US Treasury daily real par yield curve, primary, stored | Present |
| Term premia and risk-neutral yields (2y, 5y, 10y) | NY Fed ACM term premium file (ACMTP02, ACMTP05, ACMTP10; ACMRNY02, ACMRNY05, ACMRNY10), model-based, stored | Present |
| Breakevens and forwards | Derived from own stored nominal and real curves, formula in `desk/derive.py` | Derived |
| Spreads and curvature | Derived from own stored nominal yields | Derived |
| Policy rate | NY Fed EFFR, stored | Present |
| Auctions (2y, 10y, 30y) | Treasury FiscalData `auctions_query`, primary, stored in the `auction` table | Present |
| Foreign holdings | Treasury TIC major foreign holders (MFH) | Missing. The MFH files served on 24 December 2026 are stale (mfh.txt shows January 2023, mfhhis01.txt shows December 2025), so they cannot carry a current series. Not wired. |
| Fed holdings of Treasuries | Fed H.4.1 | Missing. No primary H.4.1 adapter is wired. Fed total assets enter through net liquidity on the policy tile. |
| Credit spreads | ICE BofA option-adjusted spreads, licensed, hosted on FRED as a convenience read only | Missing. Not stored under the licence policy. Shown as a gap, not proxied. |
| Broad dollar | Fed H.10 via FRED convenience read, features stored | Present as a cross-check |

## 3. Derived formulas

- Breakeven at maturity n: nominal n-year par yield minus real n-year par yield, in percentage points.
- 5y5y forward breakeven, percent: ((1 + be10/100)^10 / (1 + be5/100)^5)^(1/5) - 1, times 100.
- Forward rate from par yields (approximation, par yields treated as zero-coupon):
  - 1y1y: (1 + y2/100)^2 / (1 + y1/100) - 1
  - 2y1y: (1 + y3/100)^3 / (1 + y2/100)^2 - 1
  - 5y5y: ((1 + y10/100)^10 / (1 + y5/100)^5)^(1/5) - 1
- Spreads, percentage points: 2s10s = y10 - y2; 3m10y = y10 - y3m; 5s30s = y30 - y5.
- Curvature, percentage points: 2s5s10s = 2 * y5 - y2 - y10.
- Identities checked in the rule: 10y nominal minus 10y real minus 10y breakeven equals zero; 10y nominal minus 10y risk-neutral minus 10y term premium equals zero (to rounding).

## 4. The rule: US.R1.RATES version 1.0

**Inputs read by the rule:** `US.S6.UST_10Y`, `US.S6.UST_10Y_REAL`, `US.S6.BREAKEVEN_10Y`, `US.S6.TERM_PREM_10Y`, `US.S6.SPREAD_2S10S`, `US.S6.SPREAD_3M10Y`, `US.S6.SPREAD_5S30S`, `US.S6.CURV_2S5S10S`, `US.S6.UST_2Y`, `US.S6.UST_3M`, `US.S6.UST_5Y`, `US.S6.UST_30Y`, `US.S4.EFFR`, `US.S6.FWD_1Y1Y`, `US.S6.FWD_2Y1Y`, `US.S6.FWD_5Y5Y`, `US.S6.BE_5Y5Y`.

**Headline (earned, ordinal, optional):** the position of the 10-year nominal yield against its trailing ten years (2,520 trading days, excluding the current day).
- High: percentile at or above 80.
- Low: percentile at or below 20.
- Mid: otherwise.

**Sublabel:** the driver of the 63-trading-day move, real-led when the absolute change in the 10-year real yield is at least the absolute change in the 10-year breakeven, else breakeven-led. Shown only when the move is Rising or Falling.

**Vector (always present, the actual state read):**

| Dimension | Inputs | Thresholds |
|---|---|---|
| Level | 10y nominal, percentile | High at or above 80, Low at or below 20, else Mid |
| Real stance | 10y real, percentile | High at or above 80, Low at or below 20, else Mid |
| Inflation compensation | 10y breakeven, percentile | High at or above 80, Low at or below 20, else Mid |
| Term premium | 10y ACM term premium, percentile | High at or above 80, Low at or below 20, else Mid |
| Curve | 2s10s spread, bp | Inverted below 0, Flat from 0 to below 50, Steep at or above 50 |
| Priced path | 2y minus EFFR, bp | Cuts at or below -25, Hikes at or above +25, else On hold |
| Momentum | 10y change over 63 trading days, bp | Rising at or above +15, Falling at or below -15, else Range-bound |
| Curve momentum | 2s10s change over 63 trading days, bp | Steepening at or above +10, Flattening at or below -10, else Stable |

**Read-change flags (pre-registered, descriptive, not forecasts).** The read should be re-examined when any of these is active:

| Flag | Condition |
|---|---|
| F1 | 10y nominal moves at least 25 bp in 21 trading days |
| F2 | 2s10s moves at least 15 bp in 63 trading days |
| F3 | 10y term premium moves at least 20 bp in 63 trading days while the real yield moves less than 10 bp |
| F4 | 10y real yield moves at least 25 bp in 63 trading days |
| F5 | 5y5y forward breakeven moves at least 15 bp in 63 trading days |
| F6 | 2y minus EFFR moves at least 25 bp in 63 trading days |

**Missing and stale.** The rule is insufficient when the 10-year nominal, real or breakeven series is absent. Any other absent leg is listed in `missing`. The record is stale when every input is stale under the existing lag rule.

**Identity checks.** The rule records the residuals of the two identities above. A residual above 0.02 pp is reported as a data fault, not hidden.

## 5. Pre-registration and benchmark

- Trial id: RT-US-007, family "rates_complex", target "label", rule `US.R1.RATES` version 1.0. Written by `pipeline.seed_trials` before the first evaluation.
- Sample: monthly month-ends from 2010-01 to the latest data date, plus the latest date. Same window as the tile rules.
- Benchmarks: persistence (repeat last month's label), always-modal (most frequent label), median run length, flip rate, and hit rate after a label change against a 50 percent coin flip. Reference feature: the 10-year nominal yield level, percent.
- Nothing is tuned after the numbers are seen. The thresholds above were chosen from the worked example in `docs/00` section 2.5 and the rates rules in `docs/11`, before any scoring.

## 6. What the page shows

1. The vector and the headline, with the as-of date and data cutoff.
2. The seven questions answered: identity, position, direction, composition, drivers, uncertainty, priced in, plus what would change the read.
3. The legs table: every leg, its latest value, its as-of date, its status (present, derived, missing with reason), and a link to its source.
4. Charts: the full curve now against 3 and 12 months ago; the 10y decomposition (real and breakeven); term premium and risk-neutral yield; 2s10s history; the auction demand table.
5. The read-change flags and whether each is active.
6. The benchmark line for the rule.
7. Provenance: rule hash, trial id, sources, and missing legs.
