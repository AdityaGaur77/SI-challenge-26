"""3.6 Run Outage Ahead in any US county, in one command.

  python src/run_county.py --fips 48201 --name harris
  python src/run_county.py --fips 48201 --name harris --skip-empower

Pipeline, all from public data:
  1. Re-filters the cached national EAGLE-I year files to the county (no new downloads).
  2. Tripod rule (documented, no hand-picking): the county's internal point from the
     2023 Census Gazetteer (www2.census.gov, public domain; cached to
     data/raw/gaz_counties.zip) plus two satellites at (+0.35, +0.35)deg and
     (-0.35, -0.35)deg — a fixed NE/SW diagonal, applied identically to every county.
     NOAA history per station via Open-Meteo (CC-BY 4.0), county MAX per day.
  3. HHS emPOWER county + ZIP layers (scoped file names; Alameda's frozen files are
     never touched). ZIP pull uses resultRecordCount=1000; if 1,000 rows come back the
     output prints a truncation warning — never silent.
  4. The SAME frozen era-anchored folds (zero re-tuning) on the new county; writes
     report/county_<tag>_metrics.json and prints the honest headline table.

Frozen headline artifacts (metrics.json, multi_county.json, bay_stats.json) are never
touched. A new county writes its own artifact.
"""
import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd

from config import EAGLEI_URL, EMPOWER_BASE, FILES, PROC, RAW, REPORT, TEST_YEARS, UA, \
    WX_URL, ZIP_FIELDS
from pull import county_rows, _write_filtered
from model import catch_rate, TH

GAZ_URL = ("https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2023_Gazetteer/"
           "2023_Gaz_counties_national.zip")
GAZ_CACHE = RAW / "gaz_counties.zip"
WX_KEYS = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum",
           "wind_speed_10m_max", "wind_gusts_10m_max")
TRIPOD_OFFSET = 0.35          # degrees — one fixed rule for every county
YEARS = tuple(range(2018, 2026))
FIPS_RE = re.compile(r"^[A-Za-z0-9_-]{2,32}$")


def valid_tag(name: str) -> str:
    t = name.strip().lower()
    if not FIPS_RE.match(t):
        raise ValueError(f"--name must match [A-Za-z0-9_-] 2-32 chars, got {name!r}")
    return t


def fips5(fips: str) -> str:
    f = fips.strip().zfill(5)
    if not f.isdigit():
        raise ValueError(f"--fips must be the 5-digit county FIPS, got {fips!r}")
    return f


def internal_point(fips: str) -> tuple[float, float]:
    """Census internal point for the county (file cached on first use)."""
    if not GAZ_CACHE.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(GAZ_URL, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r:
            GAZ_CACHE.write_bytes(r.read())
    with zipfile.ZipFile(GAZ_CACHE) as z:
        txt = z.read(z.namelist()[0]).decode("ascii", errors="ignore")
    for line in txt.splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) >= 9 and parts[1].strip() == fips:
            return float(parts[8]), float(parts[9])
    raise RuntimeError(f"FIPS {fips} not found in the Census Gazetteer file")


def tripod(lat: float, lon: float) -> list[tuple[float, float, str]]:
    """THE rule: internal point plus two satellites on a fixed NE/SW diagonal."""
    return [(lat, lon, "center"),
            (round(lat + TRIPOD_OFFSET, 4), round(lon + TRIPOD_OFFSET, 4), "ne"),
            (round(lat - TRIPOD_OFFSET, 4), round(lon - TRIPOD_OFFSET, 4), "sw")]


def pull_weather(tag: str, pts) -> Path:
    out = PROC / f"weather_{tag}.csv"
    if out.exists() and out.stat().st_size > 1000:
        print(f"cached  {out}")
        return out
    acc = {}
    for lat, lon, label in pts:
        url = WX_URL.format(lat=lat, lon=lon, a="2018-01-01", b="2025-12-31")
        for attempt in range(4):
            try:
                with urllib.request.urlopen(
                        urllib.request.Request(url, headers={"User-Agent": UA}),
                        timeout=300) as r:
                    wx = json.load(r)["daily"]
                break
            except urllib.error.HTTPError as e:
                if e.code != 429 or attempt == 3:
                    raise
                time.sleep(15 * (attempt + 1))
        for i, day in enumerate(wx["time"]):
            e = acc.setdefault(day, {})
            for k in WX_KEYS:
                v = wx[k][i]
                if v is not None:
                    e[k] = max(e.get(k, -1e9), v)
    with open(out, "w", newline="") as w:
        wr = csv.writer(w); wr.writerow(["time", *WX_KEYS])
        wr.writerows([d, *[acc[d].get(k, "") for k in WX_KEYS]] for d in sorted(acc))
    print(f"saved   {out} ({len(acc)} days, 3 stations, county-MAX)")
    return out


def pull_empower(tag: str, fips: str) -> None:
    """County + ZIP layers for the new county (scoped names; Alameda untouched)."""
    c_fields = f"NAME,{ZIP_FIELDS[ZIP_FIELDS.index('Medicare_Benes'):]}"
    z_fields = f"Zip_Code,{ZIP_FIELDS}"
    f = urllib.parse.quote(f"FIPS_Code='{fips}'")
    specs = [("county", c_fields, f"empower_county_{tag}.json", "json"),
             ("zip", z_fields, f"empower_zip_{tag}.csv", "csv")]
    for layer, fields, name, kind in specs:
        url = (f"{EMPOWER_BASE}/{'1' if layer == 'zip' else '2'}/query?where={f}"
               f"&outFields={fields}&returnGeometry=false&resultRecordCount=1000&f=json")
        with urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
            data = json.load(r)
        feats = [x["attributes"] for x in data.get("features", [])]
        if layer == "zip" and len(feats) >= 1000:
            print(f"WARNING: ZIP layer returned {len(feats)} rows — possibly truncated "
                  f"at resultRecordCount=1000; note it, never silently accept")
        if layer == "county":
            (PROC / name).write_text(json.dumps(feats, indent=1))
            if feats:
                print(f"saved   {name} ({feats[0].get('NAME', '?')}: devices "
                      f"{feats[0].get('Power_Dependent_Devices_DME')})")
            else:
                print(f"note    empower county layer returned 0 rows for FIPS {fips}")
        else:
            if feats:
                with open(PROC / name, "w", newline="") as w:
                    wr = csv.DictWriter(w, fieldnames=list(feats[0]))
                    wr.writeheader()
                    wr.writerows(sorted(feats, key=lambda x: -x["Power_Dependent_Devices_DME"]))
                print(f"saved   {name} ({len(feats)} ZIP rows)")
            else:
                print(f"note    empower ZIP layer returned 0 rows for FIPS {fips}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fips", required=True, help="5-digit county FIPS, e.g. 48201")
    ap.add_argument("--name", required=True, help="short slug, e.g. harris")
    ap.add_argument("--skip-empower", action="store_true",
                    help="skip the HHS emPOWER pulls (offline mode)")
    args = ap.parse_args()
    tag, f5 = valid_tag(args.name), fips5(args.fips)
    RAW.mkdir(parents=True, exist_ok=True); PROC.mkdir(parents=True, exist_ok=True)
    REPORT.mkdir(parents=True, exist_ok=True)

    # 1. re-filter cached national files (no downloads for a county that already has all years)
    missing = [y for y in FILES
               if not (PROC / f"eaglei_{tag}_{y}.csv").exists()
               or (PROC / f"eaglei_{tag}_{y}.csv").stat().st_size <= 1000]
    if missing:
        print(f"re-filtering cached national EAGLE-I files for 2018-2025 (one pass)...")
        for y in FILES:
            src = RAW / f"eaglei_{y}.bin"
            if not src.exists():
                print(f"  download   eaglei_{y}.bin ...")
                urllib.request.urlretrieve(EAGLEI_URL.format(y=y), src)
            rows = county_rows(src, {tag: f5})[tag]
            _write_filtered(tag, y, rows)
    else:
        print(f"eaglei files for {tag} already filtered (all {len(FILES)} years)")

    # 2. weather tripod
    ilat, ilon = internal_point(f5)
    print(f"census internal point: ({ilat:.4f}, {ilon:.4f}) -> tripod rule (+/-{TRIPOD_OFFSET} deg)")
    wx_path = pull_weather(tag, tripod(ilat, ilon))

    # 3. emPOWER (optional)
    if not args.skip_empower:
        try:
            pull_empower(tag, f5)
        except Exception as e:                 # never block the model on a secondary pull
            print(f"emPOWER pull failed ({e!r}) — model continues; WHERE layer for {tag} "
                  f"is missing until this is fixed")

    # 4. the same frozen folds — zero re-tuning
    from model import weather_df
    import model
    g = model.add_features(model.daily_totals(FILES, tag).join(weather_df(wx_path), how="inner"))
    per_year, panels = [], []
    ev = 0
    c10s, c30s = [], []
    for ty in TEST_YEARS:
        df, _ = model.fold(ty, g)
        panels.append(df)
        n, _, r10, _ = catch_rate(df["actual"], df["predicted"], 10)
        _, _, r30, _ = catch_rate(df["actual"], df["predicted"], 30)
        ev += n
        c10s.append(r10); c30s.append(r30)
        per_year.append({"year": ty, "days": int(len(df)), "event_days": n,
                         "catch10": round(r10, 3), "catch30": round(r30, 3),
                         "mae": int(round((df["actual"] - df["predicted"]).abs().mean(), 0)),
                         "peak_max": int(df["actual"].max())})
        print(f"  {ty}: events {n} · catch10 {r10:.0%} · catch30 {r30:.0%} · "
              f"MAE {per_year[-1]['mae']:,} · peak {per_year[-1]['peak_max']:,}")

    acts = pd.concat([p["actual"] for p in panels])
    res = dict(county=tag, fips=f5, test_years=list(TEST_YEARS),
               folds=per_year, event_days=int(ev),
               catch10=round(float(np.mean(c10s)), 3), catch30=round(float(np.mean(c30s)), 3),
               note=("same frozen design as Alameda (era-anchored folds, TH=10,000, "
                     "identical features/baselines); zero re-tuning; weather tripod = "
                     "census internal point ±0.35° rule; not the hand-tuned Alameda tripod"),
               artifact=f"county_{tag}_metrics.json")
    (REPORT / res["artifact"]).write_text(json.dumps(res, indent=1))
    print(f"\nwrote report/{res['artifact']} — same frozen design, zero re-tuning.")
    print(f"note: 2025 was structurally harder in Alameda (grid-hardening); "
          f"any county's 2025 numbers deserve extra scrutiny.")


if __name__ == "__main__":
    main()
