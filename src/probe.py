"""Probe which eagle-i per-year download URLs actually exist (tiny ranged GETs)."""
import urllib.request
from config import UA

BASE = "https://eagle-i.doe.gov/api/aviary/download?file="
CANDIDATES = ["eaglei_outages_{y}.csv", "eaglei_{y}.csv",
              "eaglei_outages_2014_2022.csv", "eaglei_outages_2014-2022.csv"]
seen = set()
for y in range(2014, 2024):
    for name in CANDIDATES:
        f = name.format(y=y)
        if f in seen:
            continue
        seen.add(f)
        try:
            req = urllib.request.Request(BASE + f, headers={"User-Agent": UA, "Range": "bytes=0-63"})
            with urllib.request.urlopen(req, timeout=30) as r:
                first = r.read(64)
                size = r.headers.get("Content-Range", r.headers.get("Content-Length", "?"))
                print(f"{y}  OK  {f}  hdr={first[:8]!r}  size={size}")
        except Exception as e:
            print(f"{y}  --  {f}  {type(e).__name__} {str(e)[:60]}")
