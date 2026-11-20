"""3.5 Build the replay packs: one pickle per county per test year.

  python src/replay_packs.py

The app never retrains on load. For every PG&E-dominant county in the generalized
battery, the same frozen pipeline (era-anchored folds, TH=10,000, identical seeds
and hyperparameters) is re-run once at build time and ONLY the small scoring frame
(issue/landing date, actual, predicted, probability, baseline) is pickled to
src/replay_{tag}_{year}.pkl. The Alameda artifacts (src/model.pkl) are untouched.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pickle
import pandas as pd

from config import FILES, TEST_YEARS, PROC
from model import fold, add_features, daily_totals, weather_df, catch_rate

COUNTIES = ("alameda", "contracosta", "santaclara", "sonoma")
WX = {tag: (PROC / "weather.csv" if tag == "alameda" else PROC / f"weather_{tag}.csv")
      for tag in COUNTIES}


def main():
    SRC = Path(__file__).resolve().parent
    for tag in COUNTIES:
        for ty in TEST_YEARS:
            t0 = time.perf_counter()
            g = add_features(daily_totals(FILES, tag).join(weather_df(WX[tag]), how="inner"))
            df, m = fold(ty, g)                        # frozen fold design, same seeds
            pack = dict(
                county=tag, year=ty,
                actual=df["actual"].tolist(),
                predicted=[round(float(v), 1) for v in df["predicted"]],
                probability=[round(float(v), 4) for v in df["probability"]],
                baseline=[round(float(v), 4) for v in df["baseline"]],
                dates=[d.strftime("%Y-%m-%d") for d in df.index],
                catches=dict(catch10=round(catch_rate(df["actual"], df["predicted"], 10)[2], 3),
                             catch30=round(catch_rate(df["actual"], df["predicted"], 30)[2], 3)),
            )
            dst = SRC / f"replay_{tag}_{ty}.pkl"
            with open(dst, "wb") as f:
                pickle.dump(pack, f)
            print(f"{dst.name} ({time.perf_counter() - t0:.1f}s, {len(df)} days)")


if __name__ == "__main__":
    main()
