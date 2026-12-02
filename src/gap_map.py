"""3.3 Resource gap map — libraries and fire stations near the top device ZIPs.

  python src/gap_map.py

Writes report/resource_gap.json + an app-ready table. OpenStreetMap (ODbL) amenities
inside Alameda County's approximate extent (lat 37.4-38.05, lon -122.38..-121.45):

  - amenity=library        (public libraries — open by day, not 24/7)
  - amenity=fire_station   (fire stations — staffed 24/7 but NOT official cooling sites)

This is deliberately NOT a cooling-center map: the county's cooling-center list is
live-only and changes with each advisory, so it cannot be captured here honestly.
A library or fire station is a place to charge a device and wait out a heat wave —
nothing more is claimed. This part is NOT AI; it is a distance calculation.

Centroids come from the Census 2023 ZCTA Gazetteer (public domain); ZCTA 94604 has no
centroid and is excluded as everywhere else.
"""
import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd

from config import PROC, RAW, REPORT, UA

BBOX = "37.4,-122.38,38.05,-121.45"          # Alameda County approximate extent
TOP5 = ["94587", "94544", "94541", "94501", "94577"]


def build_query(bbox=BBOX, limit=500):
    return f"""
[out:json][timeout:60];
(
  node["amenity"~"library|fire_station"]({bbox});
  way["amenity"~"library|fire_station"]({bbox});
);
out center tags {limit};
"""


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlam / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def parse_sites(d) -> pd.DataFrame:
    """Overpass JSON -> named libraries / fire stations."""
    rows = []
    for e in d.get("elements", []):
        t = e.get("tags", {})
        if "lat" in e:
            lat, lon = e["lat"], e["lon"]
        else:
            c = e.get("center", {})
            lat, lon = c.get("lat"), c.get("lon")
        if lat is None or lon is None:
            continue
        name = t.get("name", "(no name)").strip()
        if name in ("", "(no name)"):
            continue                     # a node with no name is not a checkable destination
        rows.append(dict(amenity=t.get("amenity"), name=name,
                         lat=lat, lon=lon, osm_id=str(e.get("id")),
                         etype=e.get("type")))
    df = pd.DataFrame(rows, columns=["amenity", "name", "lat", "lon", "osm_id", "etype"])
    return df[df["amenity"].isin(["library", "fire_station"])].reset_index(drop=True)


def pull_sites(bbox=BBOX, cache=RAW / "osm_sites.csv", limit=500) -> pd.DataFrame:
    if cache is not None and cache.exists():
        return pd.read_csv(cache, dtype={"osm_id": str})
    url = ("https://overpass-api.de/api/interpreter?"
           + urllib.parse.urlencode({"data": build_query(bbox, limit)}))
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):             # Overpass sheds load with 429/502/503/504: back off, retry
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.load(r)
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 502, 503, 504) or attempt == 3:
                raise
            time.sleep(20 * (attempt + 1))
    df = parse_sites(d)
    if cache is not None:
        df.to_csv(cache, index=False)
    return df


def gap_rows(top5, devices, cent, sites):
    """Nearest named library and fire station (haversine from the ZCTA internal point) per ZIP."""
    rows = []
    for zc in top5:
        if zc not in cent.index:
            rows.append(dict(zip=zc, lat=None, lon=None, library=None, fire_station=None))
            continue
        lat, lon = cent.loc[zc, ["INTPTLAT", "INTPTLONG"]]
        best = {}
        for amenity in ("library", "fire_station"):
            sub = sites[sites["amenity"] == amenity]
            if sub.empty:
                best[amenity] = None
                continue
            dists = sub.apply(lambda s: haversine_km(lat, lon, s["lat"], s["lon"]), axis=1)
            i = dists.idxmin()
            best[amenity] = dict(name=sub.loc[i, "name"], km=round(float(dists.loc[i]), 1))
        rows.append(dict(zip=zc, devices=int(devices[zc]),
                         lat=round(float(lat), 4), lon=round(float(lon), 4),
                         library=best["library"], fire_station=best["fire_station"]))
    return rows


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    z = pd.read_csv(PROC / "empower_zip.csv", dtype={"Zip_Code": str})
    cent = pd.read_csv(RAW / "zcta_centroids.csv", dtype={"GEOID": str}).set_index("GEOID")
    sites = pull_sites()
    print(f"sites: {len(sites)} ({(sites.amenity == 'library').sum()} libraries, "
          f"{(sites.amenity == 'fire_station').sum()} fire stations)")

    z1 = z.drop_duplicates("Zip_Code")
    devices = dict(zip(z1["Zip_Code"], z1["Power_Dependent_Devices_DME"]))
    rows = gap_rows(TOP5, devices, cent, sites)
    res = dict(experiment="3.3 resource gap map",
               label="issue-day ZIP ranking; OSM (ODbL) amenities inside Alameda County's "
                     "approximate extent; Census 2023 ZCTA internal points; haversine distance — "
                     "explicitly NOT a cooling-center list, NOT AI, community-maintained map",
               extent_bbox=BBOX,
               note_94604="ZCTA 94604 (Oakland) absent — no centroid in the 2023 Gazetteer",
               top5=rows)
    (REPORT / "resource_gap.json").write_text(json.dumps(res, indent=1))
    for r in rows:
        print(f"{r['zip']} ({r.get('devices')} devices): "
              f"library {r['library']} km | fire station {r['fire_station']} km")


if __name__ == "__main__":
    main()
