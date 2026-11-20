"""Part B2 LOCO: leave-one-county-out evaluation on the 16 pre-registered, qualified
PG&E Electric counties (alameda … yuba? no — see report/b2_county_audit.json).

  python src/b2_loco.py

Frozen design from src/one_model.py is reused verbatim (era-anchored 3-year windows,
same features/hyperparameters/seeds, scaled share-of-customers target, leakage-safe county
features). NOTHING is re-tuned. Internal-point tripods for ALL 16 counties (the established
±0.35° rule) so the comparison is one rule everywhere — the frozen per-county tripods remain
the reference only for the four shipped counties.

Writes report/one_model_16.json with: county_customers, LOCO folds 2024+2025, pooled catch
(also for the 12 NEW counties only — the clean B7 set), per-county tables.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd

import one_model as om
from run_county import internal_point, tripod
from config import REPORT, TEST_YEARS
from model import catch_rate

INCLUDED = {  # tag: fips (all 16 pre-registered-qualified counties, DECISIONS 2026-11-12)
    "alameda": "06001", "contracosta": "06013", "kern": "06029", "marin": "06041",
    "monterey": "06053", "nevada": "06057", "placer": "06061", "plumas": "06063",
    "sacramento": "06067", "sanfrancisco": "06075", "sanjoaquin": "06077",
    "sanmateo": "06081", "santaclara": "06085", "santacruz": "06087",
    "solano": "06095", "sonoma": "06097",
}
FILES16 = (2021, 2022, 2023, 2024, 2025)   # only the pre-registered extraction years feed the folds
NEW12 = ["kern", "marin", "monterey", "nevada", "placer", "plumas",
         "sacramento", "sanfrancisco", "sanjoaquin", "sanmateo", "santacruz", "solano"]
ALL4 = ["alameda", "contracosta", "santaclara", "sonoma"]


def r(x):
    return round(float(x), 3)


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    cust = {tag: om.county_customers(tag, fips) for tag, fips in INCLUDED.items()}
    print("county customers:", json.dumps(cust, indent=1))
    frames = {}
    for tag in INCLUDED:
        ilat, ilon = internal_point(INCLUDED[tag])
        pts = tripod(ilat, ilon)
        wx = om.fetch_tripod_weather(tag, pts)
        frames[tag] = om.build_frame(tag, wx, FILES16)
    runs = {}
    for year in TEST_YEARS:
        per = {}
        for leave in INCLUDED:
            train = [t for t in INCLUDED if t != leave]
            df = om.fold_one(year, train, leave, frames, cust)
            acts = df["actual"]
            n, _, c10, _ = catch_rate(acts, df["predicted"], 10)
            _, _, c30, _ = catch_rate(acts, df["predicted"], 30)
            ma = int(round((acts - df["predicted"]).abs().mean(), 0))
            per[leave] = dict(event_days=int(n), catch10=r(c10), catch30=r(c30), mae=ma)
            print(f"  LOCO {leave:13s} {year}: events {n} · catch10 {c10:.0%} · catch30 {c30:.0%} · MAE {ma:,}")
        runs[str(year)] = per

    def pooled(tags, year):
        ev = sum(runs[year][t]["event_days"] for t in tags)
        hit10 = sum(runs[year][t]["catch10"] * runs[year][t]["event_days"] for t in tags)
        hit30 = sum(runs[year][t]["catch30"] * runs[year][t]["event_days"] for t in tags)
        return dict(events=ev, catch10=r(hit10 / ev) if ev else None,
                    catch30=r(hit30 / ev) if ev else None)

    summary = {}
    for year in (str(TEST_YEARS[0]), str(TEST_YEARS[1]), "both"):
        if year == "both":
            for label, tags in (("all16", INCLUDED), ("new12_clean", NEW12), ("all4", ALL4)):
                a, b = pooled(tags, "2024"), pooled(tags, "2025")
                ev = a["events"] + b["events"]
                summary[f"both_{label}"] = dict(
                    events=ev,
                    catch10=r((a["catch10"] * a["events"] + b["catch10"] * b["events"]) / ev),
                    catch30=r((a["catch30"] * a["events"] + b["catch30"] * b["events"]) / ev))
        else:
            summary[f"{year}_all16"] = pooled(INCLUDED, year)
            summary[f"{year}_new12_clean"] = pooled(NEW12, year)
            summary[f"{year}_all4"] = pooled(ALL4, year)

    out = dict(experiment="B2/B7 LOCO on the 16 pre-registered-qualified PG&E counties",
               protocol="DECISIONS 2026-11-12 B2 pre-registration (untouched: pooled model ships "
                        "only if the clean 2025 comparison wins)",
               label="issue-day labels, era-anchored folds, TH=10,000; internal-point tripod "
                     "rule for all 16; scaled share target; leakage-safe county features",
               customers=cust, counts={t: INCLUDED[t] for t in sorted(INCLUDED)},
               loco=runs, pooled=summary,
               event_check={t: runs["2024"][t]["event_days"] + runs["2025"][t]["event_days"]
                            for t in sorted(INCLUDED)})
    (REPORT / "one_model_16.json").write_text(json.dumps(out, indent=1))
    print("\n=== pooled LOCO summary ===")
    for k, v in summary.items():
        print(f"{k:26s} events {v['events']:3d} · catch10 {v['catch10']:.3f} · catch30 {v['catch30']:.3f}")
    print("\nwrote report/one_model_16.json")


if __name__ == "__main__":
    main()
