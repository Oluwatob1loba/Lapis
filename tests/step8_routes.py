"""The 40 routes and five redirects from 02_PAGE_MAP.md, shared by tests and scratch scripts."""

PLACES = ["us", "cn", "ng", "global"]
OBJECT_PATHS = [
    "us/rates", "us/growth", "us/inflation", "us/policy", "us/balance-sheet", "us/external",
    "us/equity-backdrop",
    "cn/growth", "cn/prices", "cn/credit", "cn/policy", "cn/external", "cn/property",
    "cn/market", "cn/cross-check",
    "ng/growth", "ng/prices", "ng/policy", "ng/external", "ng/fiscal", "ng/market", "ng/breaks",
    "ng/equity-backdrop",
    "global/oil", "global/cocoa", "global/btc", "global/eth",
]
REFERENCE = ["method", "rules", "links", "calendar", "sources", "glossary", "export", "fork"]
ROUTES = [""] + PLACES + OBJECT_PATHS + REFERENCE
REDIRECTS = {
    "board": "",
    "inflation": "us/inflation",
    "rates": "us/rates",
    "edges": "links",
    "releases": "calendar",
}
assert len(ROUTES) == 40, len(ROUTES)
