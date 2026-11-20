"""Part B2 weather: Open-Meteo archive for the 12 NEW included counties (2018-2025),
each as the Harris-style tripod: Census gazetteer internal point + fixed ±0.35° NE/SW
satellites (the documented, hand-picking-free rule). Writes weather_<tag>_ti.csv.

  python src/b2_weather.py
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
import zipfile
import io

import pandas as pd

from config import RAW, PROC, UA

NEW = {  # the 12 newly-included counties (out of the 16 qualified); the original 4 are frozen
    "kern": "06029", "marin": "06041", "monterey": "06053", "nevada": "06057",
    "placer": "06061", "plumas": "06063", "sacramento": "06067", "sanfrancisco": "06075",
    "sanjoaquin": "06077", "sanmateo": "06081", "santacruz": "06087", "solano": "06095",
}
WX_URL = ("https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}"
          "&start_date=2018-01-01&end_date=2025-12-31&daily=temperature_2m_max,"
          "temperature_2m_min,precipitation_sum,wind_speed_10m_max,wind_gusts_10m_max"
          "&timezone=America%2FLos_Angeles")
KEYS = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum",
        "wind_speed_10m_max", "wind_gusts_10m_max")


def gazetteer_points():
    with zipfile.ZipFile(RAW / "gaz_counties.zip") as z:
        name = z.namelist()[0]
        buf = io.BytesIO(z.read(name))
    df = pd.read_csv(buf, sep="\t")
    df.columns = [c.strip() for c in df.columns]
    df["GEOID"] = df["GEOID"].astype(str).str.zfill(5)
    pts = {}
    for tag, geoid in NEW.items():
        hit = df[df["GEOID"] == geoid]
        if hit.empty:
            raise RuntimeError(f"gazetteer missing {tag} {geoid}")
        lat, lon = float(hit["INTPTLAT"].iloc[0]), float(hit["INTPTLONG"].iloc[0])
        pts[tag] = ((lat, lon, "internal"),
                    (lat + 0.35, lon + 0.35, "NE"),
                    (lat - 0.35, lon - 0.35, "SW"))
    return pts


def main():
    pts = gazetteer_points()
    for tag, tripod in pts.items():
        out = PROC / f"weather_{tag}_ti.csv"
        if out.exists() and out.stat().st_size > 1000:
            print(f"cached  {out.name}")
            continue
        acc = {}
        for lat, lon, _ in tripod:
            url = WX_URL.format(lat=lat, lon=lon)
            for attempt in range(4):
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
                for k in KEYS:
                    v = wx[k][i]
                    if v is not None:
                        e[k] = max(e.get(k, -1e9), v)
            print(f"pulled  {tag} station {lat:.2f},{lon:.2f}", flush=True)
            time.sleep(1)
        with open(out, "w", newline="") as w:
            wr = csv.writer(w)
            wr.writerow(["time", *KEYS])
            wr.writerows([d, *[acc[d].get(k, "") for k in KEYS]] for d in sorted(acc))
        print(f"saved   {out.name} ({len(acc)} days)")


if __name__ == "__main__":
    main()
