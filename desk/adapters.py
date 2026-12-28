"""Source adapters. Each returns a list of chunks:
{endpoint, url, content(bytes), ctype, status, rows:[(obs_date, published_at, value, status, footnote)]}.
published_at is None unless the release states the date; the pipeline resolves it from
release_calendar (calendar) or the first-seen date (observed), never from a formula (P-1).
Ephemeral sources (FRED convenience) are fetched into memory only and never snapshotted.
"""
from __future__ import annotations

import calendar
import csv
import io
import json
import os
import re
import subprocess
import time
import xml.etree.ElementTree as ET
import zipfile
from datetime import date, datetime, timedelta

import httpx

UA = "Mozilla/5.0 (Macro Desk research; local use)"
TIMEOUT = 60.0
TREASURY_NOMINAL = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
                    "daily-treasury-rates.csv/{year}/all?type=daily_treasury_yield_curve&field_tdr_date_value={year}&page&_format=csv")
TREASURY_REAL = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
                 "daily-treasury-rates.csv/{year}/all?type=daily_treasury_real_yield_curve&field_tdr_date_value={year}&page&_format=csv")


def redact(text: str) -> str:
    """Strip secret values (API keys) from any string before it is stored or printed."""
    out = str(text)
    for name in ("BEA_API_KEY",):
        v = os.environ.get(name)
        if v:
            out = out.replace(v, "***")
    return re.sub(r"(UserID|api_key|API_KEY)=[^&\s'\"]+", r"\1=***", out, flags=re.I)


def _client() -> httpx.Client:
    return httpx.Client(timeout=TIMEOUT, follow_redirects=True, headers={"User-Agent": UA})


def parse_date(s: str) -> str:
    s = s.strip().strip('"')
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            return datetime.strptime(s[:26] if "T" in s else s, fmt).date().isoformat()
        except ValueError:
            continue
    return s[:10]


# ---------------- Treasury ----------------

def fetch_treasury(column: str, kind: str, years: list[int]) -> list[dict]:
    template = TREASURY_NOMINAL if kind == "nominal" else TREASURY_REAL
    chunks = []
    with _client() as c:
        for y in years:
            url = template.format(year=y)
            r = c.get(url)
            if r.status_code != 200 or not r.text.strip():
                continue
            rows = []
            rd = csv.DictReader(io.StringIO(r.text))
            for rec in rd:
                raw_date = rec.get("Date") or rec.get("date") or ""
                val = rec.get(column)
                if not raw_date or val in (None, "", "N/A"):
                    continue
                d = parse_date(raw_date)
                rows.append((d, None, float(val), "ok", None))
            rows.sort(key=lambda x: x[0])
            chunks.append({"endpoint": f"treasury_{kind}_{y}", "url": url, "content": r.content,
                           "ctype": "text/csv", "status": 200, "rows": rows})
    return chunks


def fetch_treasury_columns(columns: dict[str, str], kind: str, years: list[int]) -> dict[str, list[dict]]:
    """columns: {series_id: csv column name}. Each year CSV is fetched once and shared."""
    template = TREASURY_NOMINAL if kind == "nominal" else TREASURY_REAL
    out: dict[str, list[dict]] = {sid: [] for sid in columns}
    with _client() as c:
        for y in years:
            url = template.format(year=y)
            try:
                r = c.get(url)
            except Exception:
                continue
            if r.status_code != 200 or not r.text.strip():
                continue
            recs = list(csv.DictReader(io.StringIO(r.text)))
            if recs:
                lower = {k.lower(): k for k in recs[0].keys() if k}
            else:
                lower = {}
            for sid, column in columns.items():
                key = column if recs and column in recs[0] else lower.get(column.lower(), column)
                rows = []
                for rec in recs:
                    raw_date = rec.get("Date") or rec.get("date") or ""
                    val = rec.get(key)
                    if not raw_date or val in (None, "", "N/A"):
                        continue
                    d = parse_date(raw_date)
                    try:
                        v = float(val)
                    except ValueError:
                        continue
                    rows.append((d, None, v, "ok", None))
                rows.sort(key=lambda x: x[0])
                out[sid].append({"endpoint": f"treasury_{kind}_{y}", "url": url, "content": r.content,
                                 "ctype": "text/csv", "status": 200, "rows": rows})
    return out


# ---------------- NY Fed ----------------

def fetch_effr(start: str, end: str) -> list[dict]:
    url = f"https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json?startDate={start}&endDate={end}"
    with _client() as c:
        r = c.get(url)
        r.raise_for_status()
    data = r.json()
    rows = []
    for x in data.get("refRates", []):
        d = x.get("effectiveDate")
        v = x.get("percentRate")
        if d and v is not None:
            rows.append((d, None, float(v), "ok", None))
    rows.sort()
    return [{"endpoint": "nyfed_effr", "url": url, "content": r.content, "ctype": "application/json",
             "status": 200, "rows": rows}]


def fetch_effr_many(columns: dict[str, str], start: str, end: str) -> dict[str, list[dict]]:
    """One NY Fed EFFR answer feeds EFFR and the target range bounds.
    columns: {series_id: json field}, for example percentRate, targetRateFrom, targetRateTo."""
    url = f"https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json?startDate={start}&endDate={end}"
    with _client() as c:
        r = c.get(url)
        r.raise_for_status()
    data = r.json()
    out: dict[str, list[dict]] = {}
    for sid, field in columns.items():
        rows = []
        for x in data.get("refRates", []):
            d = x.get("effectiveDate")
            v = x.get(field)
            if d and v is not None:
                rows.append((d, None, float(v), "ok", None))
        rows.sort()
        out[sid] = [{"endpoint": "nyfed_effr", "url": url, "content": r.content,
                     "ctype": "application/json", "status": 200, "rows": rows}]
    return out


def fetch_sofr(start: str, end: str) -> list[dict]:
    url = f"https://markets.newyorkfed.org/api/rates/secured/sofr/search.json?startDate={start}&endDate={end}"
    with _client() as c:
        r = c.get(url)
        r.raise_for_status()
    data = r.json()
    rows = []
    for x in data.get("refRates", []):
        d = x.get("effectiveDate")
        v = x.get("percentRate")
        if d and v is not None:
            rows.append((d, None, float(v), "ok", None))
    rows.sort()
    return [{"endpoint": "nyfed_sofr", "url": url, "content": r.content, "ctype": "application/json",
             "status": 200, "rows": rows}]


def fetch_onrrp(start: str, end: str) -> list[dict]:
    url = ("https://markets.newyorkfed.org/api/rp/reverserepo/propositions/search.json"
           f"?startDate={start}&endDate={end}")
    with _client() as c:
        r = c.get(url)
        r.raise_for_status()
    data = r.json()
    ops = data.get("repo", {}).get("operations", [])
    by_date = {}
    for o in ops:
        if o.get("operationType") != "Reverse Repo":
            continue
        d = o.get("operationDate")
        amt = o.get("totalAmtAccepted")
        if d and amt is not None:
            by_date[d] = by_date.get(d, 0.0) + float(amt) / 1e9
    rows = [(d, d, v, "ok", None) for d, v in sorted(by_date.items())]
    return [{"endpoint": "nyfed_onrrp", "url": url, "content": r.content, "ctype": "application/json",
             "status": 200, "rows": rows}]


# ---------------- Treasury DTS ----------------

def fetch_dts_tga(start: str) -> list[dict]:
    base = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance"
            "?filter=account_type:eq:Treasury General Account (TGA) Closing Balance,record_date:gte:" + start +
            "&fields=record_date,close_today_bal,open_today_bal&page[size]=10000&sort=record_date")
    rows = []
    chunks = []
    with _client() as c:
        page = 1
        while True:
            url = base + f"&page[number]={page}"
            r = c.get(url)
            r.raise_for_status()
            data = r.json()
            for x in data.get("data", []):
                # close_today_bal is the closing balance; some dates report only open_today_bal
                v = x.get("close_today_bal")
                if v in (None, "null", ""):
                    v = x.get("open_today_bal")
                if v in (None, "null", ""):
                    continue
                d = x["record_date"]
                rows.append((d, d, float(v) / 1000.0, "ok", None))
            chunks.append({"endpoint": f"dts_tga_{page}", "url": url, "content": r.content,
                           "ctype": "application/json", "status": 200, "rows": []})
            pages = int(data.get("meta", {}).get("total-pages", 1) or 1)
            if page >= pages:
                break
            page += 1
    rows.sort()
    chunks[0]["rows"] = rows
    return chunks


# ---------------- BLS ----------------

def fetch_bls_many(series_ids: list[str], startyear: int, endyear: int) -> dict[str, list[dict]]:
    """BLS v2 keyless allows few requests per day and at most 10 years per request.
    One POST carries every series id, so a full build costs 3 requests, not 9."""
    url = "https://api.bls.gov/publicAPI/v2/timeseries/data/"
    out: dict[str, list[dict]] = {sid: [] for sid in series_ids}
    y = startyear
    with _client() as c:
        while y <= endyear:
            y2 = min(y + 9, endyear)
            payload = {"seriesid": series_ids, "startyear": str(y), "endyear": str(y2)}
            r = c.post(url, json=payload)
            if r.status_code != 200:
                raise RuntimeError(f"BLS HTTP {r.status_code} for {y}-{y2}")
            data = r.json()
            if data.get("status") != "REQUEST_SUCCEEDED":
                msg = "; ".join(data.get("message") or [])[:180]
                raise RuntimeError(f"BLS request not processed for {y}-{y2}: {msg}")
            for s in data.get("Results", {}).get("series", []):
                sid = s.get("seriesID")
                if sid not in out:
                    continue
                rows = []
                for x in s.get("data", []):
                    period = x.get("period", "")
                    if not period.startswith("M") or period == "M13":
                        continue
                    month = int(period[1:])
                    obs = f"{x['year']}-{month:02d}-01"
                    val = x.get("value")
                    if val in (None, "", "-"):
                        continue
                    fn = ";".join(f.get("text", "") for f in x.get("footnotes", []) if f.get("text")) or None
                    status = "preliminary" if x.get("footnotes") and any(f.get("code") == "P" for f in x["footnotes"]) else "ok"
                    rows.append((obs, None, float(val), status, fn))
                rows.sort()
                out[sid].append({"endpoint": f"bls_{sid}_{y}_{y2}", "url": url, "content": r.content,
                                 "ctype": "application/json", "status": 200, "rows": rows})
            y = y2 + 1
    return out


def fetch_bls(series_id: str, startyear: int, endyear: int) -> list[dict]:
    return fetch_bls_many([series_id], startyear, endyear)[series_id]


BLS_FLAT_URL = "https://download.bls.gov/pub/time.series/{program}/{filename}"


def fetch_bls_flat(series_ids: list[str], program: str, filename: str) -> dict[str, list[dict]]:
    """BLS flat file on download.bls.gov. The public API allows 25 keyless requests a day; the flat
    file has no such limit and one download feeds every registered series in that file.
    The snapshot keeps the header and the lines for the requested series only, not the whole file."""
    url = BLS_FLAT_URL.format(program=program, filename=filename)
    with _client() as c:
        r = c.get(url)
        r.raise_for_status()
    lines = r.text.splitlines()
    header = lines[0] if lines else ""
    want = set(series_ids)
    kept: dict[str, list[str]] = {sid: [] for sid in series_ids}
    for ln in lines[1:]:
        p = ln.split("\t")
        if p and p[0].strip() in want:
            kept[p[0].strip()].append(ln)
    out: dict[str, list[dict]] = {}
    for sid in series_ids:
        rows = []
        for ln in kept[sid]:
            p = ln.split("\t")
            if len(p) < 4:
                continue
            year, period = p[1].strip(), p[2].strip()
            if period.startswith("M"):
                if period == "M13":
                    continue
                month = int(period[1:])
            elif period.startswith("Q"):
                q = int(period[1:])
                if q not in (1, 2, 3, 4):
                    continue
                month = q * 3
            else:
                continue
            try:
                val = float(p[3].strip().replace(",", ""))
            except ValueError:
                continue
            foot = p[4].strip() if len(p) > 4 else ""
            codes = set(foot.replace(",", " ").split())
            status = "preliminary" if "P" in codes else "ok"
            rows.append((f"{year}-{month:02d}-01", None, val, status, foot or None))
        rows.sort()
        content = ("\n".join([header] + kept[sid]) + "\n").encode("utf-8")
        out[sid] = [{"endpoint": f"bls_flat_{program}", "url": url, "content": content,
                     "ctype": "text/plain; charset=utf-8", "status": 200, "rows": rows}]
    return out


# ---------------- FRED (ephemeral convenience only) ----------------

def fetch_fred_csv(series_id: str) -> list[tuple[str, float]]:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    text = None
    try:
        with _client() as c:
            r = c.get(url)
            if r.status_code == 200 and "," in r.text[:200]:
                text = r.text
    except Exception:
        text = None
    if text is None:
        out = subprocess.run(["curl", "-s", "--max-time", "40", url], capture_output=True, text=True)
        text = out.stdout
    rows = []
    rd = csv.reader(io.StringIO(text))
    header = next(rd, None)
    if not header:
        return rows
    for rec in rd:
        if len(rec) < 2 or rec[1] in ("", "."):
            continue
        try:
            rows.append((parse_date(rec[0]), float(rec[1])))
        except ValueError:
            continue
    rows.sort()
    return rows


# ---------------- BEA (needs key) ----------------

def fetch_bea(table: str, line: str, freq: str, match: str | None = None,
              start_year: int = 2010) -> list[dict]:
    key = os.environ.get("BEA_API_KEY")
    if not key:
        return []
    years = ",".join(str(y) for y in range(start_year, date.today().year + 1))
    url = ("https://apps.bea.gov/api/data/?UserID=" + key +
           f"&method=GetData&datasetname=NIPA&TableName={table}&Frequency={freq}"
           f"&Year={years}&ResultFormat=JSON")
    r = None
    with _client() as c:
        for attempt in range(4):
            r = c.get(url)
            if r.status_code == 200:
                break
            time.sleep(1.5 * (attempt + 1))
        r.raise_for_status()
    data = r.json()
    allrows = data.get("BEAAPI", {}).get("Results", {}).get("Data", []) or []
    rows = []
    picked = [x for x in allrows if str(x.get("LineNumber")) == str(line)]
    if not picked and match:
        # fall back to the line description when the line number does not match
        cands = [x for x in allrows if match.lower() in str(x.get("LineDescription", "")).lower()]
        if cands:
            best = min(cands, key=lambda x: int(str(x.get("LineNumber", "999")).split(".")[0] or 999))
            picked = [x for x in allrows if x.get("LineNumber") == best.get("LineNumber")]
    for x in picked:
        tp = x.get("TimePeriod", "")
        val = x.get("DataValue", "").replace(",", "")
        if not tp or not val:
            continue
        try:
            v = float(val)
        except ValueError:
            continue
        if freq == "Q":
            y, q = int(tp[:4]), int(tp[5])
            m = q * 3
            obs = f"{y}-{m:02d}-01"
            pub = None
        else:
            obs = f"{tp[:4]}-{tp[5:7]}-01"
            pub = None
        rows.append((obs, pub, v, "ok", None))
    rows.sort()
    return [{"endpoint": f"bea_{table}_{line}", "url": url, "content": r.content, "ctype": "application/json",
             "status": 200, "rows": rows}]


def fetch_acm_many(columns: dict[str, str]) -> dict[str, list[dict]]:
    """NY Fed ACM term premium file (xls, two sheets: ACM Monthly and ACM Daily).
    columns: {series_id: column name}, for example ACMTP10, ACMTP02, ACMRNY10.
    One download feeds every series. Free download, no key."""
    import xlrd

    url = "https://www.newyorkfed.org/medialibrary/media/research/data_indicators/ACMTermPremium.xls"
    with _client() as c:
        r = c.get(url)
        r.raise_for_status()
    wb = xlrd.open_workbook(file_contents=r.content)
    sh = wb.sheet_by_name("ACM Daily")
    hdr = [str(sh.cell_value(0, c)).strip() for c in range(sh.ncols)]
    date_col = hdr.index("DATE")
    out: dict[str, list[dict]] = {}
    for sid, column in columns.items():
        col = hdr.index(column)
        rows = []
        for i in range(1, sh.nrows):
            raw = sh.cell_value(i, date_col)
            val = sh.cell_value(i, col)
            if raw in ("", None) or val in ("", None):
                continue
            try:
                v = float(val)
            except (TypeError, ValueError):
                continue
            if isinstance(raw, float):
                d = xlrd.xldate_as_datetime(raw, wb.datemode).date().isoformat()
            else:
                d = datetime.strptime(str(raw).strip(), "%d-%b-%Y").date().isoformat()
            rows.append((d, None, v, "ok", None))
        rows.sort()
        out[sid] = [{"endpoint": "nyfed_acm", "url": url, "content": r.content,
                     "ctype": "application/vnd.ms-excel", "status": 200, "rows": rows}]
    return out


def fetch_acm() -> list[dict]:
    return fetch_acm_many({"US.S6.TERM_PREM_10Y": "ACMTP10"})["US.S6.TERM_PREM_10Y"]


def _num(v):
    if v in (None, "", "null", "None"):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


AUCTION_FIELDS = ("auction_date,security_type,security_term,high_yield,bid_to_cover_ratio,"
                  "offering_amt,total_accepted,primary_dealer_accepted,indirect_bidder_accepted,reopening,"
                  "inflation_index_security,floating_rate")


def fetch_auctions(terms: list[tuple[str, str]], start: str = "2016-01-01") -> dict:
    """Treasury FiscalData auctions_query. terms: [(security_type, security_term)].
    Returns {"chunks": [snapshot chunks], "rows": [auction dicts]}."""
    base = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"
    chunks, out = [], []
    with _client() as c:
        for stype, sterm in terms:
            filt = f"security_type:eq:{stype},security_term:eq:{sterm},auction_date:gte:{start}"
            url = (f"{base}?filter={filt}&fields={AUCTION_FIELDS}&sort=auction_date&page[size]=1000")
            r = c.get(url)
            r.raise_for_status()
            data = r.json()
            rows = data.get("data", [])
            pages = int(data.get("meta", {}).get("total-pages", 1) or 1)
            page = 1
            while page < pages:
                page += 1
                r2 = c.get(url + f"&page[number]={page}")
                r2.raise_for_status()
                rows += r2.json().get("data", [])
            chunks.append({"endpoint": f"fiscaldata_auctions_{stype}_{sterm}".replace(" ", "_"),
                           "url": url, "content": r.content, "ctype": "application/json",
                           "status": 200, "rows": []})
            for x in rows:
                total = _num(x.get("total_accepted"))
                dealer = _num(x.get("primary_dealer_accepted"))
                indirect = _num(x.get("indirect_bidder_accepted"))
                is_tips = str(x.get("inflation_index_security") or "No").lower() == "yes"
                is_frn = str(x.get("floating_rate") or "No").lower() == "yes"
                group = "Inflation-protected" if is_tips else "Floating" if is_frn else "Nominal"
                out.append({
                    "auction_date": x.get("auction_date"),
                    "security_type": x.get("security_type"),
                    "security_term": x.get("security_term"),
                    "is_inflation_protected": int(is_tips),
                    "is_floating": int(is_frn),
                    "auction_group": group,
                    "high_yield": _num(x.get("high_yield")),
                    "bid_to_cover": _num(x.get("bid_to_cover_ratio")),
                    "offering_amt": _num(x.get("offering_amt")),
                    "total_accepted": total,
                    "dealer_share": (dealer / total) if (dealer is not None and total) else None,
                    "indirect_share": (indirect / total) if (indirect is not None and total) else None,
                    "reopening": x.get("reopening"),
                    "source_url": url,
                })
    out.sort(key=lambda x: (x["auction_date"] or "", x["security_term"] or ""))
    return {"chunks": chunks, "rows": out}


# ---------------- Primary routes: Fed XML zips, DOL claims PDF, Treasury TIC ----------------
# OPEN-R03: series codes are resolved by description at every run, the description text is
# asserted, and the resolved code is recorded in source_code_log at first fetch.

H41_ZIP_URL = "https://www.federalreserve.gov/releases/h41/data/FRB_h41_xml.zip"
H10_ZIP_URL = "https://www.federalreserve.gov/releases/h10/data/FRB_h10_xml.zip"
DOL_PDF_URL = "https://www.dol.gov/ui/data.pdf"
TIC_SLT5_URL = "https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table5.html"
TIC_SLT3_URL = "https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table3.html"
TIC_MFHHIS01_URL = "https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/mfhhis01.txt"

SDMX_STRUCT = "{http://www.SDMX.org/resources/SDMXML/schemas/v1_0/structure}"
SDMX_MSG = "{http://www.SDMX.org/resources/SDMXML/schemas/v1_0/message}"
FRB_COMMON = "{http://www.federalreserve.gov/structure/compact/common}"
H41_SER = "{http://www.federalreserve.gov/structure/compact/H41_H41}"
H10_SER = "{http://www.federalreserve.gov/structure/compact/H10_H10}"
MISSING_SENTINEL = "-999999"

# (key, category, subcategory, distribution, component, series type, frequency)
H41_SPECS = {
    "total_assets": ("Assets", "Total Assets", "Total", "Total assets",
                     "Wednesday level", "Weekly (Wednesday)"),
    "total_liabc": ("Liabilities and Capital", "Total Liabilities and Capital", "Total",
                    "Total liabilities and capital", "Wednesday level", "Weekly (Wednesday)"),
    "treasuries": ("Assets", "Securities Held Outright", "Total", "U.S. Treasury securities",
                   "Wednesday level", "Weekly (Wednesday)"),
    "mbs": ("Assets", "Securities Held Outright", "Total", "Mortgage-backed securities",
            "Wednesday level", "Weekly (Wednesday)"),
    "reserves": ("Liabilities and Capital", "Other Factors Draining Reserve Balances", "Total",
                 "Reserve balances with Federal Reserve Banks", "Wednesday level", "Weekly (Wednesday)"),
    "rrp_total": ("Liabilities and Capital", "Liabilities", "Total",
                  "Reverse repurchase agreements", "Wednesday level", "Weekly (Wednesday)"),
    "on_rrp": ("Liabilities and Capital", "Liabilities", "Total",
               "Reverse repurchase agreements: Others", "Wednesday level", "Weekly (Wednesday)"),
    "tga": ("Liabilities and Capital", "Liabilities", "Total",
            "Deposits with FR Banks, other than reserve balances: U.S. Treasury, General Account",
            "Wednesday level", "Weekly (Wednesday)"),
    "cic": ("Liabilities and Capital", "Other Factors Draining Reserve Balances", "Total",
            "Currency in circulation", "Wednesday level", "Weekly (Wednesday)"),
}
H41_UNIT_ASSERT = "Currency"

# key -> exact CL_FX description; daily business-day series only
H10_SPECS = {
    "broad": "Nominal Broad Dollar Index",
    "afe": "Nominal Advanced Foreign Economies Dollar Index",
    "eme": "Nominal Emerging Market Economies Dollar Index",
    "cny": "China / Yuan Renminbi",
}
H10_FREQ_DESC = "Business day"


def _norm_desc(el) -> str:
    return " ".join("".join(el.itertext()).split())


def _codelists(struct_bytes: bytes) -> dict[str, dict[str, str]]:
    root = ET.fromstring(struct_bytes)
    out: dict[str, dict[str, str]] = {}
    for cl in root.iter(SDMX_STRUCT + "CodeList"):
        cid = cl.get("id")
        codes = {}
        for c in cl.iter(SDMX_STRUCT + "Code"):
            desc = c.find(SDMX_STRUCT + "Description")
            codes[c.get("value")] = _norm_desc(desc) if desc is not None else ""
        out[cid] = codes
    return out


def _assert_desc(codes: dict[str, str], desc: str, what: str) -> str:
    """Assert expected description text on every run and return its code."""
    for code, got in codes.items():
        if got == desc:
            return code
    raise RuntimeError(f"OPEN-R03: unresolved {what}: description {desc!r} not present")


def _sdmx_series(data_bytes: bytes, series_ns: str):
    """Stream (attrib, [(date, value)]) from an FRB compact SDMX data file."""
    obs_tag = FRB_COMMON + "Obs"
    ser_tag = series_ns + "Series"
    root = ET.fromstring(data_bytes)
    for el in root.iter(ser_tag):
        obs = []
        for o in el.iter(obs_tag):
            if o.get("OBS_STATUS") != "A":
                continue
            v = o.get("OBS_VALUE")
            if v in (None, "", MISSING_SENTINEL):
                continue
            try:
                obs.append((o.get("TIME_PERIOD"), float(v)))
            except (TypeError, ValueError):
                continue
        yield el.attrib, obs


def parse_h41_xml(struct_bytes: bytes, data_bytes: bytes) -> tuple[dict[str, list[tuple[str, float]]], dict[str, dict]]:
    """Resolve H.4.1 table 5 Wednesday levels by description; assert every text on every run."""
    cl = _codelists(struct_bytes)
    for name in ("CL_CATEGORY", "CL_SUBCATEGORY", "CL_DISTRIBUTION", "CL_COMPONENT",
                 "CL_SERIESTYPE", "CL_FREQ", "CL_UNIT"):
        if name not in cl:
            raise RuntimeError(f"OPEN-R03: missing SDMX codelist {name}")
    want = {}
    for key, (cat, sub, dist, comp, stype, freq) in H41_SPECS.items():
        want[key] = (
            _assert_desc(cl["CL_CATEGORY"], cat, "category"),
            _assert_desc(cl["CL_SUBCATEGORY"], sub, "subcategory"),
            _assert_desc(cl["CL_DISTRIBUTION"], dist, "distribution"),
            _assert_desc(cl["CL_COMPONENT"], comp, "component"),
            _assert_desc(cl["CL_SERIESTYPE"], stype, "series type"),
            _assert_desc(cl["CL_FREQ"], freq, "frequency"),
        )
    unit_code = _assert_desc(cl["CL_UNIT"], H41_UNIT_ASSERT, "unit")
    picked: dict[str, list[tuple[str, float]]] = {}
    codes: dict[str, dict] = {}
    for attr, obs in _sdmx_series(data_bytes, H41_SER):
        sig = (attr.get("CATEGORY"), attr.get("SUBCATEGORY"), attr.get("DISTRIBUTION"),
               attr.get("COMPONENT"), attr.get("SERIESTYPE"), attr.get("FREQ"))
        for key, expected in want.items():
            if sig == expected:
                if attr.get("UNIT") != unit_code:
                    raise RuntimeError(f"OPEN-R03: H.4.1 unit mismatch for {key}: {attr.get('UNIT')}")
                if key in picked:
                    # Some H.4.1 series have two aliases with identical descriptions; allow
                    # a one million dollar rounding difference on legacy rows.
                    prev = dict(picked[key])
                    cur = dict(obs)
                    if set(prev) != set(cur) or any(abs(prev[d] - cur[d]) > 1.0 for d in prev):
                        raise RuntimeError(f"OPEN-R03: conflicting H.4.1 description match for {key}")
                    codes[key].setdefault("aliases", []).append(attr["SERIES_NAME"])
                    continue
                picked[key] = sorted(set(obs))
                codes[key] = {"code": attr["SERIES_NAME"], "description": H41_SPECS[key][3],
                              "unit": H41_UNIT_ASSERT, "unit_mult": attr.get("UNIT_MULT")}
    missing = sorted(set(want) - set(picked))
    if missing:
        raise RuntimeError(f"OPEN-R03: unresolved H.4.1 legs: {', '.join(missing)}")
    return picked, codes


def parse_h10_xml(struct_bytes: bytes, data_bytes: bytes) -> tuple[dict[str, list[tuple[str, float]]], dict[str, dict]]:
    """Resolve H.10 daily dollar indexes and CNY per USD by description."""
    cl = _codelists(struct_bytes)
    fx_codes = {key: _assert_desc(cl["CL_FX"], desc, "FX")
                for key, desc in H10_SPECS.items()}
    freq_code = _assert_desc(cl["CL_FREQ"], H10_FREQ_DESC, "frequency")
    picked: dict[str, list[tuple[str, float]]] = {}
    codes: dict[str, dict] = {}
    for attr, obs in _sdmx_series(data_bytes, H10_SER):
        if attr.get("FREQ") != freq_code:
            continue
        for key, fx in fx_codes.items():
            if attr.get("FX") == fx:
                if key in picked:
                    raise RuntimeError(f"OPEN-R03: ambiguous H.10 description match for {key}")
                picked[key] = sorted(set(obs))
                codes[key] = {"code": attr["SERIES_NAME"], "description": H10_SPECS[key],
                              "unit": cl["CL_UNIT"].get(attr.get("UNIT"), attr.get("UNIT"))}
    missing = sorted(set(fx_codes) - set(picked))
    if missing:
        raise RuntimeError(f"OPEN-R03: unresolved H.10 legs: {', '.join(missing)}")
    return picked, codes


def fetch_fed_h41() -> tuple[dict[str, list[tuple[str, float]]], dict[str, dict], bytes]:
    with _client() as c:
        r = c.get(H41_ZIP_URL)
        r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        rows, codes = parse_h41_xml(z.read("H41_struct.xml"), z.read("H41_data.xml"))
    return rows, codes, r.content


def fetch_fed_h10() -> tuple[dict[str, list[tuple[str, float]]], dict[str, dict], bytes]:
    with _client() as c:
        r = c.get(H10_ZIP_URL)
        r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        rows, codes = parse_h10_xml(z.read("H10_struct.xml"), z.read("H10_data.xml"))
    return rows, codes, r.content


DOL_SA_TITLE = "Seasonally Adjusted US Weekly UI Claims (in thousands)"
DOL_ROW_RE = re.compile(r"([A-Z][a-z]+ \d{1,2}, \d{4})\s+(\d[\d,]*)\s+([+-]?\d+)\s+(\d+\.\d+)")


def parse_dol_claims_pdf(pdf_bytes: bytes) -> list[tuple[str, None, float, str, None]]:
    """Read the 54 weekly rows of the seasonally adjusted table, in thousands."""
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(pdf_bytes))
    text = "\n".join((p.extract_text() or "") for p in reader.pages)
    if DOL_SA_TITLE not in text:
        raise RuntimeError("OPEN-R03: DOL seasonally adjusted table title not found")
    rows = []
    for raw_date, initial, _chg, _avg in DOL_ROW_RE.findall(text):
        d = datetime.strptime(raw_date, "%B %d, %Y").date().isoformat()
        rows.append((d, None, float(initial.replace(",", "")), "ok", None))
    if len(rows) != 54:
        raise RuntimeError(f"OPEN-R03: expected 54 DOL SA weekly rows, got {len(rows)}")
    rows.sort(key=lambda x: x[0])
    return rows


def fetch_dol_claims() -> tuple[list[tuple[str, None, float, str, None]], bytes]:
    with _client() as c:
        r = c.get(DOL_PDF_URL)
        r.raise_for_status()
    return parse_dol_claims_pdf(r.content), r.content


DOL_HISTORY_URL = "https://oui.doleta.gov/unemploy/wkclaims/report.asp"


def parse_dol_claims_history(content: bytes, min_rows: int = 3000) -> list[tuple[str, str, float, str, None, str]]:
    """National seasonally adjusted initial claims history from the DOL query form (S-14).

    Returns (obs_date, published_at, thousands, 'ok', None, 'assumed'). published_at is the
    week ended plus the documented 5-day lag, an assumption, not a calendar release date.
    """
    root = ET.fromstring(content)
    if root.tag != "r539cyNational":
        raise RuntimeError(f"OPEN-R01: unexpected DOL history root {root.tag!r}")
    rows = []
    for w in root.findall("week"):
        d = (w.findtext("weekEnded") or "").strip()
        sa = (w.findtext("InitialClaims/SA") or "").replace(",", "").strip()
        if not d or not sa or not sa[0].isdigit():
            continue
        ended = datetime.strptime(d, "%m/%d/%Y").date()
        rows.append((ended.isoformat(), (ended + timedelta(days=5)).isoformat(),
                     float(sa) / 1000.0, "ok", None, "assumed"))
    if len(rows) < min_rows:
        raise RuntimeError(f"OPEN-R01: expected a long DOL history, got {len(rows)} rows")
    return sorted(set(rows), key=lambda r: (r[0], r[1]))


def fetch_dol_claims_history(start_year: int = 1967, end_year: int = 2026) -> list[dict]:
    form = {"level": "us", "strtdate": str(start_year), "enddate": str(end_year),
            "filetype": "xml", "final_yr": str(end_year + 1)}
    with _client() as c:
        r = c.post(DOL_HISTORY_URL, data=form, timeout=120)
        r.raise_for_status()
    rows = parse_dol_claims_history(r.content)
    return [{"endpoint": "dol_claims_history_xml", "url": DOL_HISTORY_URL, "content": r.content,
             "ctype": "application/xml", "status": 200, "rows": rows}]


def _plain_html(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def parse_tic_slt5(html: str) -> dict[str, list[tuple[str, None, float, str, None]]]:
    """Major foreign holders: Grand Total and Of Which: Foreign Official, USD billions."""
    text = _plain_html(html)
    if "Table 5: Major Foreign Holders of Treasury Securities" not in text:
        raise RuntimeError("OPEN-R03: slt_table5 title not found")
    months = re.findall(r"\b(20\d{2}-\d{2})\b", text)
    if not months or months[0] != "2026-10":
        raise RuntimeError(f"OPEN-R03: slt_table5 latest month is {months[:1]}, expected 2026-10")
    out: dict[str, list[tuple[str, None, float, str, None]]] = {}
    for key, label in (("tic_total_slt5", "Grand Total"), ("tic_official", "Of Which: Foreign Official")):
        m = re.search(re.escape(label) + r"((?:\s+[\d,.]+){13})", text)
        if not m:
            raise RuntimeError(f"OPEN-R03: slt_table5 row {label!r} not found")
        vals = m.group(1).split()
        out[key] = sorted((f"{ym}-01", None, float(v), "ok", None)
                          for ym, v in zip(months[:len(vals)], vals))
    # cross-check: Grand Total is in billions of dollars
    assert abs(dict((d, v) for d, _, v, _, _ in out["tic_total_slt5"])["2026-10-01"] - 9326.0) < 0.05
    return out


def parse_tic_slt3(html: str) -> dict[str, list[tuple[str, None, float, str, None]]]:
    """Table 3 Grand Total monthly history, 2020-01 onward. Values converted to USD billions."""
    text = _plain_html(html)
    if "Table 3: U.S. Treasury Securities Held by Foreign Residents" not in text:
        raise RuntimeError("OPEN-R03: slt_table3 title not found")
    # Capture all seven numeric columns explicitly.
    row_re = re.compile(
        r"Grand Total 99996 (\d{4}-\d{2})\s+([\d.]+|n\.a\.)\s+([\d.]+|-?[\d.]+|n\.a\.)\s+"
        r"([\d.]+|n\.a\.)\s+([\d.]+|-?[\d.]+|n\.a\.)\s+([\d.]+|-?[\d.]+|n\.a\.)\s+"
        r"([\d.]+|n\.a\.)\s+([\d.]+|-?[\d.]+|n\.a\.)"
    )
    found = row_re.findall(text)
    if len(found) < 80:
        raise RuntimeError(f"OPEN-R03: expected 82 slt_table3 Grand Total rows, got {len(found)}")
    num = lambda s: None if s == "n.a." else float(s) / 1000.0  # noqa: E731
    keys = ("tic_total", "tic_net_sales", "tic_valchg")
    acc = {k: [] for k in keys}
    for ym, pos, net, _lt_pos, _lt_net, valchg, _st_pos, _st_net in found:
        d = f"{ym}-01"
        for k, v in zip(keys, (num(pos), num(net), num(valchg))):
            if v is not None:
                acc[k].append((d, None, v, "ok", None))
    out = {k: sorted(v) for k, v in acc.items()}
    if abs(dict((d, v) for d, _, v, _, _ in out["tic_total"])["2026-10-01"] - 9326.013) > 0.01:
        raise RuntimeError("OPEN-R03: slt_table3 October 2026 total disagrees with published 9,326,013 USD million")
    return out


def parse_tic_mfhhis01(text: str) -> dict[str, list[tuple[str, None, float, str, None]]]:
    """Older MFH basis (2000 to 2019 only), kept separate from the live TIC series."""
    if "MAJOR FOREIGN HOLDERS OF TREASURY SECURITIES" not in text or "(in billions of dollars)" not in text:
        raise RuntimeError("OPEN-R03: mfhhis01 title or units not found")
    lines = text.splitlines()
    rows = []
    year = None
    for line in lines:
        ym = re.match(r"Country\t(20\d{2})\t", line)
        if ym:
            year = int(ym.group(1))
            continue
        if line.startswith("Grand Total\t") and year:
            vals = [v.strip() for v in line.split("\t")[1:] if v.strip()]
            for i, v in enumerate(vals[:12]):  # Dec, Nov, ..., Jan
                month = 12 - i
                d = f"{year:04d}-{month:02d}-01"
                if d >= "2020-01-01":
                    continue  # never join the older basis into the live period
                rows.append((d, None, float(v), "ok", None))
    if len(rows) < 200:
        raise RuntimeError(f"OPEN-R03: expected the pre-2020 mfhhis01 Grand Total history, got {len(rows)}")
    return {"tic_old_basis": sorted(set(rows))}


def fetch_tic() -> tuple[dict[str, list[tuple[str, None, float, str, None]]], list[dict]]:
    with _client() as c:
        r5 = c.get(TIC_SLT5_URL)
        r3 = c.get(TIC_SLT3_URL)
        rh = c.get(TIC_MFHHIS01_URL)
        for r in (r5, r3, rh):
            r.raise_for_status()
    out = {}
    out.update(parse_tic_slt5(r5.text))
    out.update(parse_tic_slt3(r3.text))
    out.update(parse_tic_mfhhis01(rh.text))
    chunks = [
        {"endpoint": "tic_slt5", "url": TIC_SLT5_URL, "content": r5.content,
         "ctype": "text/html", "status": 200, "rows": []},
        {"endpoint": "tic_slt3", "url": TIC_SLT3_URL, "content": r3.content,
         "ctype": "text/html", "status": 200, "rows": []},
        {"endpoint": "tic_mfhhis01", "url": TIC_MFHHIS01_URL, "content": rh.content,
         "ctype": "text/plain", "status": 200, "rows": []},
    ]
    return out, chunks



# ---------------- Philadelphia Fed RTDSM vintage files (step 12, local only) ----------------

RTDSM_BASE = "https://www.philadelphiafed.org"
RTDSM_FILES = {
    "US.S1.PAYROLLS": ("employMvMd.xlsx", "EMPLOY", "monthly", "monthly", "level"),
    "US.S1.UNRATE": ("rucQvMd.xlsx", "RUC", "quarterly", "monthly", "level"),
    "US.S3.CPI_CORE": ("pcpixMvMd.xlsx", "PCPIX", "monthly", "monthly", "level"),
    "US.S1.GDP_REAL": ("ROUTPUTQvQd.xlsx", "ROUTPUT", "quarterly", "quarterly", "qoq_saar"),
}
RTDSM_START = "2010-01-01"
RTDSM_VINTAGE_START = "2010-01-01"


def _clean_xlsx(content: bytes) -> bytes:
    """Strip malformed core.xml dates that openpyxl rejects in RTDSM workbooks."""
    import io
    import zipfile
    z = zipfile.ZipFile(io.BytesIO(content))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as w:
        for name in z.namelist():
            b = z.read(name)
            if name == "docProps/core.xml":
                b = re.sub(rb"<dcterms:(?:created|modified)[^>]*>.*?</dcterms:(?:created|modified)>", b"", b)
            w.writestr(name, b)
    return out.getvalue()


def _rtdsm_vintage_date(code: str, kind: str) -> str | None:
    m = re.fullmatch(r"[A-Z]+(\d{2})(?:M(\d{1,2})|Q([1-4]))", code)
    if not m:
        return None
    year = 2000 + int(m.group(1))
    if m.group(2):
        month = int(m.group(2))
        last = calendar.monthrange(year, month)[1]
        return f"{year:04d}-{month:02d}-{last:02d}"
    q = int(m.group(3))
    mid = (q - 1) * 3 + 2
    return f"{year:04d}-{mid:02d}-15"


def _rtdsm_obs_date(label: str, kind: str) -> str | None:
    if kind == "monthly":
        m = re.fullmatch(r"(\d{4}):(\d{1,2})", label)
        if not m:
            return None
        return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}-01"
    m = re.fullmatch(r"(\d{4}):Q([1-4])", label)
    if not m:
        return None
    month = (int(m.group(2)) - 1) * 3 + 1
    return f"{int(m.group(1)):04d}-{month:02d}-01"


def parse_rtdsm(content: bytes, series_id: str) -> list[tuple[str, str, float, str, None, str]]:
    """Change-only vintage rows: (obs_date, published_at, value, status, footnote, basis)."""
    import openpyxl
    filename, code, vkind, okind, transform = RTDSM_FILES[series_id]
    wb = openpyxl.load_workbook(io.BytesIO(_clean_xlsx(content)), read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    it = ws.iter_rows(values_only=True)
    header = next(it)
    vintages = []
    for col, code_name in enumerate(header[1:], start=1):
        if not isinstance(code_name, str) or not code_name.startswith(code):
            continue
        pub = _rtdsm_vintage_date(code_name.strip(), vkind)
        if pub and pub >= RTDSM_VINTAGE_START:
            vintages.append((col, pub))
    vintages.sort(key=lambda x: x[1])
    if not vintages:
        raise RuntimeError(f"RTDSM: no vintages found in {filename} for {series_id}")
    rows = []
    if transform != "qoq_saar":
        for raw in it:
            label = raw[0]
            if not isinstance(label, str):
                continue
            obs = _rtdsm_obs_date(label.strip(), okind)
            if not obs or obs < RTDSM_START:
                continue
            prev = None
            for col, pub in vintages:
                v = raw[col] if col < len(raw) else None
                if not isinstance(v, (int, float)) or isinstance(v, bool):
                    continue
                value = float(v)
                if prev is None or abs(value - prev) > 1e-9:
                    rows.append((obs, pub, value, "ok", None, "assumed"))
                    prev = value
    else:
        # Re-read levels by vintage and convert each to q/q SAAR using the prior quarter.
        levels = {}
        for raw in ws.iter_rows(min_row=2, values_only=True):
            label = raw[0]
            if not isinstance(label, str):
                continue
            obs = _rtdsm_obs_date(label.strip(), okind)
            if not obs or obs < "2009-01-01":
                continue
            levels[obs] = raw
        quarters = sorted(levels)
        for col, pub in vintages:
            prev = None
            for obs in quarters:
                if obs < RTDSM_START:
                    continue
                idx = quarters.index(obs) - 1
                prior = quarters[idx] if idx >= 0 else None
                a = levels[obs][col] if col < len(levels[obs]) else None
                b = levels[prior][col] if prior and col < len(levels[prior]) else None
                if not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or b <= 0:
                    continue
                value = ((float(a) / float(b)) ** 4 - 1.0) * 100.0
                if prev is None or abs(value - prev) > 1e-6:
                    rows.append((obs, pub, value, "ok", None, "assumed"))
                    prev = value
    wb.close()
    return sorted(set(rows), key=lambda r: (r[0], r[1]))


def fetch_rtdsm(series_id: str) -> list[dict]:
    filename = RTDSM_FILES[series_id][0]
    url = f"{RTDSM_BASE}/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/data-files/xlsx/{filename}"
    with _client() as c:
        r = c.get(url, timeout=120)
        r.raise_for_status()
    rows = parse_rtdsm(r.content, series_id)
    if not rows:
        raise RuntimeError(f"RTDSM returned no change-only rows for {series_id}")
    return [{"endpoint": f"rtdsm_{filename}", "url": url, "content": r.content,
             "ctype": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
             "status": 200, "rows": rows}]
