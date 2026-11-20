"""2.11 More test years: can 2022 and 2023 join the hold-out?

  python src/more_test_years.py

Writes report/more_test_years.json. The plan asks whether the scaled target from
2.3 rescues 2022 and 2023 as test years in spite of EAGLE-I's 2023 reporting change.
This script runs era-anchored folds for 2022 and 2023 on the SAME frozen design
(observed weather, TH=10,000 — note: 2022/2023's EAGLE-I coverage differs from the
reporting-comparable era; conclusions are labeled with that caveat) and asks two
questions the plan demands be answered before adding them:

  1. Do those years produce any usable storm days at all under the SAME threshold?
  2. Do their best storms line up with known high-impact weather, or does the
     reporting change suppress mid-level events (the documented 2018/2019 issue)?

If the reporting change makes them unfair, they are NOT added, and why is stated.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd

from config import FILES, REPORT
from model import fold, add_features, daily_totals, weather_df, TH, catch_rate

CANDIDATE_YEARS = (2022, 2023)


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))

    rows, folds = {}, []
    for ty in CANDIDATE_YEARS:
        try:
            df, _ = fold(ty, g)
            acts = df["actual"]
            n, _, r10, _ = catch_rate(acts, df["predicted"], 10)
            _, _, r30, _ = catch_rate(acts, df["predicted"], 30)
            rows[str(ty)] = dict(
                test_days=int(len(df)),
                event_days=int((acts >= TH).sum()),
                biggest_day=int(acts.max()),
                catch30=round(r30, 3), catch10=round(r10, 3),
                mae=int(round((acts - df["predicted"]).abs().mean(), 0)),
                scorable=True)
        except RuntimeError as e:
            rows[str(ty)] = dict(scorable=False, reason=str(e))
        print(str(ty), json.dumps(rows[str(ty)], indent=2))

    # reference rows: the frozen 2024/2025 folds, side by side
    ref, _ = fold(2024, g)
    ref2, _ = fold(2025, g)
    rows["2024_reference"] = dict(test_days=int(len(ref)),
                                  event_days=int((ref["actual"] >= TH).sum()),
                                  biggest_day=int(ref["actual"].max()))
    rows["2025_reference"] = dict(test_days=int(len(ref2)),
                                  event_days=int((ref2["actual"] >= TH).sum()),
                                  biggest_day=int(ref2["actual"].max()))
    res = dict(experiment="2.11 more test years",
               label="era-anchored folds on the frozen design; 2022/2023 score the same "
                     "threshold and metric family as the headline folds — no recalibration",
               candidates=rows,
               note=("EAGLE-I per-utility coverage changed around 2023 (2023 renames the "
                     "outage column to `sum` and adds rows). Pre-2023 winters under-record "
                     "mid-level events (2019-02-13: gust 103 mph + 100 mm rain -> only 569 "
                     "out; not physical). If 2022/2023 event counts are consistent with "
                     "2024/2025 they may enter as extra evidence; if they are suppressed "
                     "they must not join, and why is stated."))
    (REPORT / "more_test_years.json").write_text(json.dumps(res, indent=1))
    print("\nwrote report/more_test_years.json")


if __name__ == "__main__":
    main()
