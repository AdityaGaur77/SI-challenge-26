"""2.7 Tell weather outages from other outages.

  python src/weathersplit.py

Writes report/weathersplit.json. Some giant outage days have calm weather; the
tool cannot see cause. This experiment labels each hold-out storm day by its
LANDING-day observed gust (>=40 km/h = wind-driven, else non-weather) and reports
the watchlist's catch rate separately for the two classes — the honest answer to
"is the model a weather tool, and is that enough?"

Rule is fixed once (a 40 km/h gust threshold, roughly advisory-level) and applied
to both folds. It is a labeling convention, not a model input — nothing is tuned.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd

from config import FILES, TEST_YEARS, REPORT
from model import fold, add_features, daily_totals, weather_df, TH, catch_rate

GUST_RULE = 40.0          # km/h, landing-day observed gust; fixed, never tuned


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
    all_rows = []
    for ty in TEST_YEARS:
        df, _ = fold(ty, g)
        # landing-day weather is the CONTENT of the issue-day row's *_next columns
        for d, row in df.iterrows():
            if row["actual"] < TH:
                continue
            landing = d + pd.Timedelta(days=1)
            gust = float(g.loc[d, "gust_next"]) if not pd.isna(g.loc[d, "gust_next"]) else None
            all_rows.append(dict(issue=d.strftime("%Y-%m-%d"), landing=landing.strftime("%Y-%m-%d"),
                                 year=ty, actual=int(row["actual"]),
                                 gust_kmh=None if gust is None else round(gust, 1),
                                 caught=bool(d in set(df["predicted"].nlargest(30).index))))
    all_rows = pd.DataFrame(all_rows).sort_values(["year", "landing"]).reset_index(drop=True)
    all_rows["wind_driven"] = all_rows["gust_kmh"].fillna(0) >= GUST_RULE

    per_year = {}
    for ty in TEST_YEARS:
        a = all_rows[all_rows["year"] == ty]
        w, nw = a[a["wind_driven"]], a[~a["wind_driven"]]
        per_year[str(ty)] = dict(
            event_days=int(len(a)),
            weather_driven={"n": int(len(w)), "caught": int(w["caught"].sum()),
                            "gust_min": float(w["gust_kmh"].min()) if len(w) else None,
                            "gust_max": float(w["gust_kmh"].max()) if len(w) else None},
            non_weather={"n": int(len(nw)), "caught": int(nw["caught"].sum()),
                         "gust_list": [float(v) for v in nw["gust_kmh"]]})
    tot = dict(event_days=int(len(all_rows)),
               weather_driven=dict(n=int(all_rows["wind_driven"].sum()),
                                   caught=int(all_rows[all_rows["wind_driven"]]["caught"].sum())),
               non_weather=dict(n=int((~all_rows["wind_driven"]).sum()),
                                caught=int(all_rows[~all_rows["wind_driven"]]["caught"].sum())))
    res = dict(experiment="2.7 weather vs non-weather storm days",
               label="issue-day labels; landing-day observed gust >= 40 km/h = wind-driven; "
                     "frozen folds/threshold; no tuning",
               gust_rule_kmh=GUST_RULE, events=all_rows.to_dict("records"),
               per_year=per_year, pooled=tot,
               note="non-weather events (grid ops, PSPS-pattern days) are OUT OF SCOPE for "
                    "the model; this split measures exactly what fraction of the hold-out "
                    "is in scope and how well the watchlist does on it")
    (REPORT / "weathersplit.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({"per_year": per_year, "pooled": tot}, indent=2))


if __name__ == "__main__":
    main()
