"""Generalization battery: the SAME frozen pipeline re-run on three more Bay-Area counties.

  python src/pull.py counties   # filter cached national files + per-county weather once
  python src/multi_county.py    # era-anchored folds per county -> report/multi_county.json

Lineage of the design is unchanged: era-anchored 3-year training windows, end-of-day
knowledge horizon, station-tripod weather, impact-ranked watchlist, 10,000-customer storm
threshold. Only the geography changes. The frozen Alameda artifacts are never touched.
"""
import json
import time

import numpy as np
import pandas as pd

from config import COUNTIES, FILES, PROC, REPORT, TEST_YEARS
from model import TH, add_features, bl, catch_rate, daily_totals, fold, weather_df

WX_PATH = {tag: (PROC / "weather.csv" if tag == "alameda" else PROC / f"weather_{tag}.csv")
           for tag in COUNTIES}
PEAKS = {}      # for the multi-county narrative: each county's biggest hold-out day


def run_county(tag):
    t0 = time.perf_counter()
    g = add_features(daily_totals(FILES, tag).join(weather_df(WX_PATH[tag]), how="inner"))
    acts, panels = [], []
    ev, c10, c30, d10, d30, bts = 0, [], [], [], [], set()
    err = []
    for ty in TEST_YEARS:
        df, _ = fold(ty, g)
        acts.append(df["actual"])
        panels.append(df)
        n, _, r10, t10 = catch_rate(df["actual"], df["predicted"], 10)
        _, _, r30, t30 = catch_rate(df["actual"], df["predicted"], 30)
        ev += n
        c10.append(r10); c30.append(r30)
        d10.append(catch_rate(df["actual"], df["probability"], 10)[2])
        d30.append(catch_rate(df["actual"], df["probability"], 30)[2])
        bts |= {d for d in t10 + t30 if df["actual"].loc[d] >= TH}   # union: no double-count
        err.append((df["actual"] - df["predicted"]).abs())
        PEAKS[(tag, ty)] = int(df["actual"].max())
    acts = pd.concat(acts)
    err = pd.concat(err)
    res = dict(county=tag, test_days=int(len(acts)),
               event_days=int(ev), caught_days=len(bts),
               catch10=round(np.mean(c10), 3), catch30=round(np.mean(c30), 3),
               climatology10=round(np.mean([catch_rate(p["actual"], p["baseline"], 10)[2] for p in panels]), 3),
               climatology30=round(np.mean([catch_rate(p["actual"], p["baseline"], 30)[2] for p in panels]), 3),
               persist10=round(np.mean([catch_rate(p["actual"], p["persistence"], 10)[2] for p in panels]), 3),
               persist30=round(np.mean([catch_rate(p["actual"], p["persistence"], 30)[2] for p in panels]), 3),
               det10=round(np.mean(d10), 3), det30=round(np.mean(d30), 3),
               mae=int(round(err.mean(), 0)),
               peak_median=int(acts.median()), peak_max=int(acts.max()),
               seconds=round(time.perf_counter() - t0, 1))
    return res


if __name__ == "__main__":
    REPORT.mkdir(parents=True, exist_ok=True)
    rows = [run_county(tag) for tag in COUNTIES]
    (REPORT / "multi_county.json").write_text(json.dumps(rows, indent=1))
    cols = "county|days|events(>=10k)|caught|catch10|catch30|det10|det30|clim10|clim30|persist10|persist30|MAE|median|peak"
    print(f"| {cols} |")
    print(f"|{'|'.join(':---:' for _ in cols.split('|'))}|")
    for r in rows:
        print(f"| {r['county']} | {r['test_days']} | {r['event_days']} | {r['caught_days']} "
              f"| {r['catch10']:.0%} | {r['catch30']:.0%} | {r['det10']:.0%} | {r['det30']:.0%} "
              f"| {r['climatology10']:.0%} | {r['climatology30']:.0%} "
              f"| {r['persist10']:.0%} | {r['persist30']:.0%} | {r['mae']:,} | {r['peak_median']:,} "
              f"| {r['peak_max']:,} |")
