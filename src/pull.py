"""Outage Ahead data pipeline - stdlib only, so it runs before numpy lands.

  python src/pull.py eaglei|empower|weather|all

- eaglei : download Eagle-I yearly CSVs (~1.3 GB each), keep only FIPS 06001 rows
- empower: pull Alameda ZIP/county at-risk counts from the HHS emPOWER REST API
- weather: pull 2024-2025 daily weather history (Open-Meteo archive, model data)
Idempotent: outputs are reused if they already exist.
"""
import csv, gzip, io, json, os, sys, time, urllib.request, urllib.error, zipfile
from config import (RAW, PROC, FIPS, FILES, YEARS, LAT, WX_POINTS, UA, EAGLEI_URL, ZIP_FIELDS,
                    EMPOWER_BASE, WX_URL, COUNTIES)


def fetch(url, dst):
    """Stream a URL to disk (via .part, then rename). Skip if already cached."""
    if dst.exists() and dst.stat().st_size:
        print(f"cached  {dst.name}")
        return dst
    tmp = dst.with_name(dst.name + ".part")
    print(f"download {dst.name} ...")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r, open(tmp, "wb") as f:
        n = 0
        while chunk := r.read(1 << 20):
            f.write(chunk)
            n += len(chunk)
            if n % (200 << 20) < (1 << 20):
                print(f"  {n/1e9:.2f} GB", flush=True)
    os.replace(tmp, dst)
    return dst


def open_any(path):
    """Transparently open a zip/gzip/plain text file for reading."""
    magic = open(path, "rb").read(4)
    if magic[:4] == b"PK\x03\x04":
        z = zipfile.ZipFile(path)
        return io.TextIOWrapper(z.open(z.namelist()[0]), newline="", errors="ignore")
    if magic[:2] == b"\x1f\x8b":
        return io.TextIOWrapper(gzip.GzipFile(path), newline="", errors="ignore")
    return open(path, newline="", errors="ignore")


def county_rows(dst, fips_map):
    """One pass over a national yearly file -> {tag: rows} for all requested FIPS.

    allowed customer-outage column names evolve by year (2023 renames to `sum`).
    """
    allowed = {"customers_out", "sum", "sum_customers_out", "customers"}
    out = {tag: [] for tag in fips_map}
    fi = ti = oi = None
    want = {f.zfill(5): tag for tag, f in fips_map.items()}
    with open_any(dst) as r:
        for row in csv.reader(r):
            if fi is None:                              # header row
                keys = [c.strip().lower() for c in row]
                try:
                    fi = next(i for i, c in enumerate(keys) if "fips" in c)
                    ti = next(i for i, c in enumerate(keys) if "date" in c or "time" in c)
                    oi = next(i for i, c in enumerate(keys) if c in allowed)
                except StopIteration:
                    fi = None                           # not a real header (footer?) — keep scanning
                continue
            tag = want.get(row[fi].strip().zfill(5))
            if tag:
                out[tag].append((row[ti], row[oi]))
    return out


def _write_filtered(tag, y, rows):
    out = PROC / f"eaglei_{tag}_{y}.csv"
    exists = out.exists() and out.stat().st_size > 1000       # >header-only means real data
    if not exists and rows:
        with open(out, "w", newline="") as w:
            wr = csv.writer(w)
            wr.writerow(["ts", "customers"])
            wr.writerows(rows)
    if rows or exists:
        print(f"{'. cached' if exists else 'kept    '} eaglei_{tag}_{y}.csv ({len(rows):,} rows)")


def eaglei():
    """Filter huge national yearly files down to Alameda (kept as the frozen pipeline input)."""
    for y in FILES:
        dst = RAW / f"eaglei_{y}.bin"
        cached_any = (PROC / f"eaglei_alameda_{y}.csv").exists() and \
            (PROC / f"eaglei_alameda_{y}.csv").stat().st_size > 1000
        if cached_any:
            print(f"cached  eaglei_{y}.bin filtered -> alameda")
            continue
        fetch(EAGLEI_URL.format(y=y), dst)
        rows = county_rows(dst, {"alameda": FIPS})["alameda"]
        _write_filtered("alameda", y, rows)


def empower_query(layer, fips, fields):
    """All rows of one emPOWER layer for a county FIPS (pages until the server stops truncating)."""
    feats, off = [], 0
    while True:
        url = (f"{EMPOWER_BASE}/{layer}/query?where=FIPS_Code%3D%27{fips}%27&outFields={fields}"
               f"&returnGeometry=false&resultRecordCount=200&resultOffset={off}&f=json")
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
            data = json.load(r)
        if "error" in data:
            raise RuntimeError(f"emPOWER layer {layer}: {data['error']}")
        got = [f["attributes"] for f in data["features"]]
        feats += got
        if not got or not data.get("exceededTransferLimit"):
            return feats
        off += len(got)


def empower(fips=FIPS, zip_name="empower_zip.csv", county_name="empower_county.json"):
    """At-risk Medicare counts by ZIP and county, straight from HHS (default: Alameda)."""
    fields = {1: f"Zip_Code,{ZIP_FIELDS}", 2: f"NAME,{ZIP_FIELDS[ZIP_FIELDS.index('Medicare_Benes'):]}"} # layer 2 has NAME, no ZIP
    for layer, name in ((1, zip_name), (2, county_name)):
        feats = empower_query(layer, fips, fields[layer])
        if not feats:
            raise ValueError(f"emPOWER layer {layer} returned no rows for FIPS {fips}")
        out = PROC / name
        if name.endswith("json"):
            out.write_text(json.dumps(feats, indent=1))
        else:
            with open(out, "w", newline="") as w:
                dw = csv.DictWriter(w, fieldnames=list(feats[0])); dw.writeheader()
                dw.writerows(sorted(feats, key=lambda f: -f["Power_Dependent_Devices_DME"]))
        print(f"saved   {name} ({len(feats)} rows)")


def weather():
    """Daily Open-Meteo archive weather (gridded model data), per-day COUNTY MAX over WX_POINTS, 2014-2025.

    Three points per county. The Jan 12 2024 outage (15,741 out) still reads only 26 km/h at all
    three points: a documented miss, not a station problem.
    """
    keys = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum",
            "wind_speed_10m_max", "wind_gusts_10m_max")
    acc = {}
    for lat, lon, _ in WX_POINTS:
        url = WX_URL.format(lat=lat, lon=lon, a="2014-01-01", b="2025-12-31")
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180) as r:
            wx = json.load(r)["daily"]
        for i, day in enumerate(wx["time"]):
            e = acc.setdefault(day, {})
            for k in keys:
                v = wx[k][i]
                if v is not None:
                    e[k] = max(e.get(k, -1e9), v)
    with open(PROC / "weather.csv", "w", newline="") as w:
        wr = csv.writer(w); wr.writerow(["time", *keys])
        wr.writerows([d, *[acc[d].get(k, "") for k in keys]] for d in sorted(acc))
    print(f"saved   weather.csv ({len(acc)} days, {len(WX_POINTS)} stations)")


def counties():
    """Generalization battery: re-filter the cached national year files for the other CA
    counties (no new downloads) and pull each county's station-tripod weather archive."""
    fmap = {tag: c["fips"] for tag, c in COUNTIES.items() if tag != "alameda"}
    for y in FILES:
        res = county_rows(RAW / f"eaglei_{y}.bin", fmap)
        for tag, rows in res.items():
            _write_filtered(tag, y, rows)
    for tag, c in COUNTIES.items():
        if tag == "alameda":
            continue                       # alameda's weather.csv already cached (frozen)
        out = PROC / f"weather_{tag}.csv"
        if out.exists() and out.stat().st_size > 1000:
            print(f"cached  {out.name}")
            continue
        keys = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum",
                "wind_speed_10m_max", "wind_gusts_10m_max")
        acc = {}
        for lat, lon, _ in c["pts"]:
            url = WX_URL.format(lat=lat, lon=lon, a="2018-01-01", b="2025-12-31")
            for attempt in range(4):       # Open-Meteo throttles bursts: back off, resume
                try:
                    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}),
                                                timeout=180) as r:
                        wx = json.load(r)["daily"]
                    break
                except urllib.error.HTTPError as e:
                    if e.code != 429 or attempt == 3:
                        raise
                    time.sleep(15 * (attempt + 1))
            for i, day in enumerate(wx["time"]):
                e = acc.setdefault(day, {})
                for k in keys:
                    v = wx[k][i]
                    if v is not None:
                        e[k] = max(e.get(k, -1e9), v)
        with open(out, "w", newline="") as w:
            wr = csv.writer(w); wr.writerow(["time", *keys])
            wr.writerows([d, *[acc[d].get(k, "") for k in keys]] for d in sorted(acc))
        print(f"saved   {out.name} ({len(acc)} days, {len(c['pts'])} stations)")


if __name__ == "__main__":
    for p in (RAW, PROC):
        p.mkdir(parents=True, exist_ok=True)
    tasks = {"eaglei": eaglei, "empower": empower, "weather": weather, "counties": counties}
    argv = sys.argv[1:] or ["all"]
    todo = tasks if "all" in argv else {k: tasks[k] for k in argv if k in tasks}
    for run in todo.values():
        run()
