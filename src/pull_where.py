"""Where-to-check-first for the 16 B2 counties: emPOWER ZIP device counts + nearest library / fire station.

  python src/pull_where.py [tag ...]      (default: all 16)

Per county writes report/where/<tag>_zip_priority.csv, <tag>_gap.csv and merges the county into
report/where/summary.json. Same method as Alameda (model.py zip_priority, gap_map.py):
  - ZIPs come from the emPOWER ZIP layer filtered by that county's FIPS_Code. A ZIP that straddles
    counties is counted in full in every county emPOWER lists it under (no splitting); a ZIP listed
    twice inside one county keeps its highest device count (Alameda's rule).
  - Ranked by Power_Dependent_Devices_DME; share_pct / cum_pct as in zip_priority.csv.
  - Gap table = top-5 device ZIPs, haversine from the Census 2023 ZCTA internal point to the nearest
    named OSM library / fire station. One Overpass query per county over the top-5 ZIPs' bounding box
    padded by PAD degrees (nearest site is only searched inside that box).
A failed source is recorded in summary.json "problems"; numbers are never filled in.
"""
import csv, io, json, sys, time, urllib.request, zipfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd

from config import COUNTIES16, EMPOWER_BASE, PROC, RAW, REPORT, UA
import gap_map
import pull

OUT = REPORT / "where"
PAD = 0.3                                   # degrees (~30 km) around the top-5 ZIP points
GAZ_ZCTA = ("https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2023_Gazetteer/"
            "2023_Gaz_zcta_national.zip")
DEV = "Power_Dependent_Devices_DME"


def priority_table(feats) -> pd.DataFrame:
    z = pd.DataFrame(feats).sort_values(DEV, ascending=False, kind="stable")
    z = z.drop_duplicates("Zip_Code").reset_index(drop=True)   # keep the highest row per ZIP
    z["Zip_Code"] = z["Zip_Code"].astype(str).str.zfill(5)
    total = z[DEV].sum()
    z.insert(0, "rank", z.index + 1)
    z["share_pct"] = (z[DEV] / total * 100).round(2)
    z["cum_pct"] = z["share_pct"].cumsum().round(1)
    return z[["rank", "Zip_Code", "Medicare_Benes", DEV, "share_pct", "cum_pct"]]


def centroids() -> pd.DataFrame:
    """ZCTA internal points for the whole US (Census 2023 Gazetteer, cached)."""
    cache = RAW / "gaz_zcta.zip"
    if not cache.exists():
        req = urllib.request.Request(GAZ_ZCTA, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r:
            cache.write_bytes(r.read())
    with zipfile.ZipFile(cache) as z:
        txt = z.read(z.namelist()[0]).decode("ascii", errors="ignore")
    df = pd.read_csv(io.StringIO(txt), sep="\t", dtype={"GEOID": str})
    df.columns = [c.strip() for c in df.columns]
    return df.set_index("GEOID")[["INTPTLAT", "INTPTLONG"]]


def layer_date() -> str:
    try:
        req = urllib.request.Request(f"{EMPOWER_BASE}/1?f=json", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            ms = json.load(r).get("editingInfo", {}).get("lastEditDate")
        return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d") if ms else "not published by service"
    except Exception as e:
        return f"unknown ({type(e).__name__})"


def fetch_empower(tag, fips):
    pull.empower(fips, f"empower_zip_{tag}.csv", f"empower_county_{tag}.json")
    zips = pd.read_csv(PROC / f"empower_zip_{tag}.csv", dtype={"Zip_Code": str})
    county = json.loads((PROC / f"empower_county_{tag}.json").read_text())
    return zips.to_dict("records"), county


def bbox_for(zips, cent):
    pts = cent.reindex(zips).dropna()
    if pts.empty:
        raise ValueError("no ZCTA internal point for any top-5 ZIP")
    return (f"{pts.INTPTLAT.min() - PAD:.4f},{pts.INTPTLONG.min() - PAD:.4f},"
            f"{pts.INTPTLAT.max() + PAD:.4f},{pts.INTPTLONG.max() + PAD:.4f}")


def gap_table(prio, cent, get_sites):
    top5 = list(prio["Zip_Code"][:5])
    sites = get_sites(bbox_for(top5, cent))
    rows = gap_map.gap_rows(top5, dict(zip(prio["Zip_Code"], prio[DEV])), cent, sites)
    flat = []
    for r in rows:
        f = dict(zip=r["zip"], devices=r.get("devices"), lat=r["lat"], lon=r["lon"])
        for k in ("library", "fire_station"):
            f[k], f[k + "_km"] = (r[k]["name"], r[k]["km"]) if r.get(k) else (None, None)
        flat.append(f)
    return pd.DataFrame(flat)


def process(tag, fetch_zip, cent, get_sites, out=OUT):
    """One county -> summary dict. Every source failure goes in 'problems'; nothing is invented."""
    c = COUNTIES16[tag]
    s = dict(tag=tag, name=c["name"], fips=c["fips"], empower_total_devices=None, zip_count=None,
             top10_share_pct=None, gap_rows=0, problems=[],
             source_url=f"{EMPOWER_BASE}/1 (ZIP) and /2 (county), FIPS_Code={c['fips']}",
             pulled_utc=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    try:
        feats, county = fetch_zip(tag, c["fips"])
        prio = priority_table(feats)
        prio.to_csv(out / f"{tag}_zip_priority.csv", index=False)
        s.update(empower_total_devices=int(county[0][DEV]), zip_count=len(prio),
                 top10_share_pct=float(prio["cum_pct"].iloc[min(9, len(prio) - 1)]))
    except Exception as e:
        s["problems"].append(f"emPOWER: {type(e).__name__}: {e}")
        return s
    try:
        g = gap_table(prio, cent, get_sites)
        g.to_csv(out / f"{tag}_gap.csv", index=False)
        s["gap_rows"] = len(g)
        if g["library"].isna().any() or g["fire_station"].isna().any():
            s["problems"].append("gap: some top-5 ZIPs have no centroid or no named site in the search box")
    except Exception as e:
        s["problems"].append(f"gap/Overpass: {type(e).__name__}: {e}")
    return s


def main(tags):
    OUT.mkdir(parents=True, exist_ok=True)
    pull.PROC.mkdir(parents=True, exist_ok=True)
    date = layer_date()
    f = OUT / "summary.json"
    summ = json.loads(f.read_text()) if f.exists() else {}
    try:
        cent = centroids()
    except Exception as e:
        cent, cerr = pd.DataFrame(columns=["INTPTLAT", "INTPTLONG"]), f"centroids: {type(e).__name__}: {e}"
    else:
        cerr = None
    for i, tag in enumerate(tags):
        if i:
            time.sleep(10)                  # be polite to Overpass / ArcGIS
        s = process(tag, fetch_empower, cent,
                    lambda bb: gap_map.pull_sites(bb, cache=None, limit=2000))
        s["data_date"] = date
        if cerr:
            s["problems"].append(cerr)
        summ[tag] = s
        print(tag, {k: s[k] for k in ("empower_total_devices", "zip_count", "top10_share_pct", "gap_rows", "problems")})
        f.write_text(json.dumps(dict(sorted(summ.items())), indent=1))


if __name__ == "__main__":
    tags = sys.argv[1:] or list(COUNTIES16)
    bad = [t for t in tags if t not in COUNTIES16]
    if bad:
        sys.exit(f"unknown county tag(s): {bad}")
    main(tags)
