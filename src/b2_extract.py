"""Part B2 extraction: national EAGLE-I yearly files -> per-county cached CSVs + audit.

  python src/b2_extract.py

Pre-registered 2026-11-12 (DECISIONS, tag `b2-preregistered-2026-11-12`): the 47 counties
of PG&E's published Electric service area (tariffbook, Advice 6900-E), FIPS verified against
the Census 2023 Gazetteer (`data/raw/gaz_counties.zip`, GEOIDs zero-padded).

Extracts 2021-2025 (training + hold-out years; older years stay out per the era rule) and
writes `data/processed/eaglei_<tag>_<year>.csv` (ts, customers), skipping files that already
exist (idempotent). Prints the county audit and writes `report/b2_county_audit.json`:
rows per county-year, daily-peak event days across 2024-2025, and whether the county meets
both pre-registered inclusion rules (complete years + >=5 pooled hold-out event days).

No analysis beyond the counts is done here — counting is not choosing.
"""
import csv
import io
import json
import zipfile
from datetime import datetime

import pandas as pd

from config import RAW, PROC, REPORT

CANDIDATES = {
    "alameda": "06001", "alpine": "06003", "amador": "06005", "butte": "06007",
    "calaveras": "06009", "colusa": "06011", "contracosta": "06013", "eldorado": "06017",
    "fresno": "06019", "glenn": "06021", "humboldt": "06023", "kern": "06029",
    "kings": "06031", "lake": "06033", "lassen": "06035", "madera": "06039",
    "marin": "06041", "mariposa": "06043", "mendocino": "06045", "merced": "06047",
    "monterey": "06053", "napa": "06055", "nevada": "06057", "placer": "06061",
    "plumas": "06063", "sacramento": "06067", "sanbenito": "06069",
    "sanfrancisco": "06075", "sanjoaquin": "06077", "sanluisobispo": "06079",
    "sanmateo": "06081", "santabarbara": "06083", "santaclara": "06085",
    "santacruz": "06087", "shasta": "06089", "sierra": "06091",
    "siskiyou": "06093", "solano": "06095", "sonoma": "06097", "stanislaus": "06099",
    "sutter": "06101", "tehama": "06103", "trinity": "06105", "tulare": "06107",
    "tuolumne": "06109", "yolo": "06113", "yuba": "06115",
}
YEARS = (2021, 2022, 2023, 2024, 2025)
ALLOWED = {"customers_out", "sum", "sum_customers_out", "customers"}
EVENT_THRESHOLD = 10_000


def open_year(path):
    with zipfile.ZipFile(path) as z:
        name = z.namelist()[0]
        return io.TextIOWrapper(z.open(name), encoding="utf-8", errors="replace", newline="")


def main():
    PROC.mkdir(parents=True, exist_ok=True)
    audit = {}
    for tag, fips in CANDIDATES.items():
        audit[tag] = {"fips": fips, "fips_name": fips,
                      "rows": {str(y): None for y in YEARS}, "events_2024_2025": 0,
                      "status": "not_extracted"}

    for y in YEARS:
        src = RAW / f"eaglei_{y}.bin"
        if not src.exists():
            print(f"MISSING {src} — skipping year (inclusion CANNOT be established for {y})")
            continue
        # open writers only for files we still need
        writers = {}
        for tag in CANDIDATES:
            out = PROC / f"eaglei_{tag}_{y}.csv"
            if out.exists() and out.stat().st_size > 1000:
                continue                      # keep-existing rule: never overwrite frozen files
            writers[tag] = open(out, "w", newline="")
            csv.writer(writers[tag]).writerow(["ts", "customers"])
        fi = ti = oi = None
        want = {f: tag for tag, f in CANDIDATES.items()}
        rows = {tag: 0 for tag in writers}
        peaks = {}                            # (tag, date) -> peak
        with open_year(src) as r:
            for row in csv.reader(r):
                if fi is None:
                    keys = [c.strip().lower() for c in row]
                    try:
                        fi = next(i for i, c in enumerate(keys) if "fips" in c)
                        ti = next(i for i, c in enumerate(keys) if "date" in c or "time" in c)
                        oi = next(i for i, c in enumerate(keys) if c in ALLOWED)
                    except StopIteration:
                        fi = None                       # footer, keep scanning
                    continue
                tag = want.get(row[fi].strip().zfill(5))
                if tag and tag in writers:
                    writers[tag].write(",".join((row[ti], row[oi])) + "\n")
                    rows[tag] += 1
                    if y in (2024, 2025):
                        day = row[ti][:10]
                        key = (tag, day)
                        v = row[oi]
                        customers = float(v) if v not in ("", None) else 0.0
                        if customers > peaks.get(key, 0.0):
                            peaks[key] = customers
        for tag, w in writers.items():
            w.close()
        for tag in CANDIDATES:
            if tag in rows:
                audit[tag]["rows"][str(y)] = rows[tag]
                print(f"kept    eaglei_{tag}_{y}.csv ({rows[tag]:,} rows)")
            else:
                print(f"cached  eaglei_{tag}_{y}.csv (not re-extracted)")
        print(f"\n{y} done\n")

    # events + inclusion verdicts from the CACHED files (single shared definition)
    for tag in CANDIDATES:
        events = 0
        complete = True
        for y in YEARS:
            out = PROC / f"eaglei_{tag}_{y}.csv"
            if not out.exists() or out.stat().st_size <= 1000:
                complete = False
                audit[tag]["rows"][str(y)] = audit[tag]["rows"][str(y)] or 0
                continue
            d = pd.read_csv(out, parse_dates=["ts"])
            d = d.dropna(subset=["ts"])
            d["customers"] = pd.to_numeric(d["customers"], errors="coerce").fillna(0)
            peak = d.groupby(d["ts"].dt.normalize())["customers"].max()
            if audit[tag]["rows"][str(y)] is None:
                audit[tag]["rows"][str(y)] = int(len(d))
            if y in (2024, 2025):
                events += int((peak >= EVENT_THRESHOLD).sum())
        audit[tag]["events_2024_2025"] = events
        audit[tag]["complete_2021_2025"] = complete
        audit[tag]["included"] = bool(complete and events >= 5)
        audit[tag]["status"] = ("include" if audit[tag]["included"]
                                else "exclude: incomplete years" if not complete
                                else "exclude: fewer than 5 hold-out event days")

    included = [t for t, a in audit.items() if a["included"]]
    print("\n" + "=" * 72)
    print(f"INCLUDED ({len(included)}):", ", ".join(sorted(included)))
    print("EXCLUDED:")
    for t, a in sorted(audit.items()):
        if not a["included"]:
            print(f"  {t:15s} events={a['events_2024_2025']:<4d} {a['status']}")
    report = dict(
        protocol="DECISIONS 2026-11-12 B2 pre-registration (tag b2-preregistered-2026-11-12)",
        source="PG&E Electric tariffbook Advice 6900-E (47 counties); FIPS verified vs Census 2023 Gazetteer",
        extraction="one pass per national yearly zip, streaming, keep-existing rule; 2023 sum renamed",
        event_threshold=EVENT_THRESHOLD,
        generated_at=datetime.now().isoformat(timespec="seconds"),
        included_count=len(included),
        included=sorted(included),
        counties=audit,
    )
    (REPORT / "b2_county_audit.json").write_text(json.dumps(report, indent=1))
    print("\nwrote report/b2_county_audit.json")


if __name__ == "__main__":
    main()
