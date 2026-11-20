"""Part B7 weather: Open-Meteo Previous Runs (_previous_day1) for the 12 NEW tripods.

  python src/b7_weather.py

Same construction as the fairtest (src/fairtest.py): hourly _previous_day1 series per
tripod station 2024-01-01..2025-12-31, aggregated to daily county-MAX, cached as
data/raw/wxfc_<tag>_{0,1,2}_day1.csv (the tag makes these distinct from the frozen four
counties' tripods). Points: Census gazetteer internal point ±0.35° NE/SW (same rule as
src/b2_weather.py and run_county.py).
"""
import time
import urllib.error
import urllib.request
import zipfile
import io

import pandas as pd

from config import RAW, UA

NEW = {
    "kern": "06029", "marin": "06041", "monterey": "06053", "nevada": "06057",
    "placer": "06061", "plumas": "06063", "sacramento": "06067",
    "sanfrancisco": "06075", "sanjoaquin": "06077", "sanmateo": "06081",
    "santacruz": "06087", "solano": "06095",
}
BASE = ("https://previous-runs-api.open-meteo.com/v1/forecast"
        "?latitude={lat}&longitude={lon}&timezone=America%2FLos_Angeles"
        "&start_date=2024-01-01&end_date=2025-12-31"
        "&hourly=temperature_2m_previous_day1,wind_speed_10m_previous_day1,"
        "wind_gusts_10m_previous_day1,precipitation_previous_day1"
        "&wind_speed_unit=kmh&format=csv")


def gazetteer_points():
    with zipfile.ZipFile(RAW / "gaz_counties.zip") as z:
        buf = io.BytesIO(z.read(z.namelist()[0]))
    df = pd.read_csv(buf, sep="\t")
    df.columns = [c.strip() for c in df.columns]
    df["GEOID"] = df["GEOID"].astype(str).str.zfill(5)
    pts = {}
    for tag, geoid in NEW.items():
        hit = df[df["GEOID"] == geoid].iloc[0]
        lat, lon = float(hit["INTPTLAT"]), float(hit["INTPTLONG"])
        pts[tag] = ((lat, lon), (lat + 0.35, lon + 0.35), (lat - 0.35, lon - 0.35))
    return pts


def main():
    pts = gazetteer_points()
    for tag, tripod in pts.items():
        for i, (lat, lon) in enumerate(tripod):
            dst = RAW / f"wxfc_{tag}_{i}_day1.csv"
            if dst.exists() and dst.stat().st_size > 10_000:
                print(f"cached  {dst.name}")
                continue
            url = BASE.format(lat=lat, lon=lon)
            for attempt in range(6):
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": UA})
                    with urllib.request.urlopen(req, timeout=600) as r:
                        dst.write_bytes(r.read())
                    time.sleep(1.5)
                    print(f"kept    {dst.name} ({dst.stat().st_size:,} bytes)")
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 429 and attempt < 5:
                        time.sleep(15 * (attempt + 1))
                        continue
                    raise


if __name__ == "__main__":
    main()
