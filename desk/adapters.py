"""Source adapters. Each returns a list of chunks:
{endpoint, url, content(bytes), ctype, status, rows:[(obs_date, published_at, value, status, footnote)]}.
Ephemeral sources (FRED convenience) are fetched into memory only and never snapshotted.
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import subprocess
import time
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


def _month_end_plus(obs_date: str, days: int) -> str:
    return (date.fromisoformat(obs_date) + timedelta(days=days)).isoformat()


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
                rows.append((d, d, float(val), "ok", None))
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
                    rows.append((d, d, v, "ok", None))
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
            rows.append((d, d, float(v), "ok", None))
    rows.sort()
    return [{"endpoint": "nyfed_effr", "url": url, "content": r.content, "ctype": "application/json",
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
                    rows.append((obs, _month_end_plus(obs, 40), float(val), status, fn))
                rows.sort()
                out[sid].append({"endpoint": f"bls_{sid}_{y}_{y2}", "url": url, "content": r.content,
                                 "ctype": "application/json", "status": 200, "rows": rows})
            y = y2 + 1
    return out


def fetch_bls(series_id: str, startyear: int, endyear: int) -> list[dict]:
    return fetch_bls_many([series_id], startyear, endyear)[series_id]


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
            pub = _month_end_plus(obs, 100)
        else:
            obs = f"{tp[:4]}-{tp[5:7]}-01"
            pub = _month_end_plus(obs, 40)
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
            rows.append((d, d, v, "ok", None))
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
                  "offering_amt,total_accepted,primary_dealer_accepted,indirect_bidder_accepted,reopening")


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
                out.append({
                    "auction_date": x.get("auction_date"),
                    "security_type": x.get("security_type"),
                    "security_term": x.get("security_term"),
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
