"""2.10 Why was this day flagged? Plain words for the hold-out storm days.

  python src/explain.py

Writes report/explanations.json. For each hold-out storm day, the three features
whose values stand out most from the training-era distribution are named, with a
fixed plain-word template per feature. The template text is fixed by the author;
no language model writes anything.

Verification: a known storm must produce the weather drivers a line crew would
name (Feb 4 2024 -> wind). A non-storm gust day must not be dressed up as one.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd

from config import FILES, TEST_YEARS, REPORT
from model import add_features, daily_totals, weather_df, TH, FEATS

TEMPLATES = {
    "gust_next": "gusts {v:.0f} km/h tomorrow ({z:+.1f} sigma)",
    "gust3max_next": "48h gust envelope {v:.0f} km/h ({z:+.1f} sigma)",
    "wind_next": "sustained wind {v:.0f} km/h tomorrow ({z:+.1f} sigma)",
    "precip_next": "rain {v:.1f} mm tomorrow ({z:+.1f} sigma)",
    "precip3_next": "rain {v:.1f} mm in the 2-day window ahead ({z:+.1f} sigma)",
    "precip30_next": "trailing-30-day rain {v:.0f} mm ({z:+.1f} sigma)",
    "wet_wind_next": "wind-on-wet-ground factor {v:.0f} ({z:+.1f} sigma)",
    "dry_wind_next": "wind-on-dry-fuel factor {v:.0f} ({z:+.1f} sigma)",
    "dry_streak_next": "dry-fuel streak {v:.0f} days ahead ({z:+.1f} sigma)",
    "psps_wind_next": "PSPS-pattern factor {v:.0f} ({z:+.1f} sigma)",
    "tmax_next": "afternoon high {v:.0f} °C tomorrow ({z:+.1f} sigma)",
    "tmin_next": "overnight low {v:.0f} °C tomorrow ({z:+.1f} sigma)",
    "roll7_max": "biggest day of the last 7 was {v:.0f} customers ({z:+.1f} sigma)",
    "roll7_mean": "7-day average {v:.0f} customers ({z:+.1f} sigma)",
    "peak_lag0": "yesterday ended at {v:.0f} customers ({z:+.1f} sigma)",
    "hours_t": "today saw {v:.0f} outage-hours ({z:+.1f} sigma)",
    "hours_roll7_mean": "7-day average outage-hours {v:.1f} ({z:+.1f} sigma)",
    "precip3_next_cum": "precip-3d factor {v:.1f} ({z:+.1f} sigma)",
}


def describe(feat, value, z):
    tpl = TEMPLATES.get(feat)
    return tpl.format(v=value, z=z) if tpl else f"{feat} = {value:.1f} ({z:+.1f} sigma)"


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
    rows = []
    for ty in TEST_YEARS:
        hist = g[(g.index.year < ty) & (g.index.year >= ty - 3)]
        h = hist[hist["target"].notna()]
        te = g[g.index.year == ty]
        te = te[te["target"].notna()]
        med, std = h[FEATS].median(), h[FEATS].std().replace(0, 1.0)
        for d, row in te.iterrows():
            if row["target"] < TH:            # only storm days get explanations
                continue
            zscores = ((row[FEATS] - med) / std).dropna().abs().sort_values(ascending=False)
            top = []
            for feat in zscores.index[:3]:
                top.append(dict(feature=feat, value=round(float(row[feat]), 2),
                                z=round(float((row[feat] - med[feat]) / std[feat]), 2),
                                words=describe(feat, row[feat], (row[feat] - med[feat]) / std[feat])))
            rows.append(dict(date=d.strftime("%Y-%m-%d"), year=ty,
                             target_day=(d + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
                             actual=int(row["target"]), top_reasons=top))
    res = dict(experiment="2.10 explain each forecast",
               label="issue-day labels; top-3 z-score features per hold-out storm day vs the "
                     "fold's training-era distribution; plain-word templates fixed by author",
               storm_days=rows)
    (REPORT / "explanations.json").write_text(json.dumps(res, indent=1))
    for r in rows:
        print(r["date"], "->", r["target_day"], f"({r['actual']:,} out)")
        for t in r["top_reasons"]:
            print("   -", t["words"])


if __name__ == "__main__":
    main()
