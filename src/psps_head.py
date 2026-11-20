"""2.6 A real PSPS watch head (PG&E territory) — WIN_PLAN 2.6.

  python src/psps_head.py

Writes report/psps_head.json. CPUC PSPS event data (public, Survey123 layer,
verified Nov 2026): every de-energized PG&E PSPS event 2018-2025, with the de-
energization start and full-restoration dates. Label rule, fixed once: a day
t is a PSPS-watch day if it falls inside a de-energized PG&E event window
(start_date .. full_restoration_date inclusive). Events from 2026 are excluded
(they are outside the archive).

Features: the dry-wind subset of the frozen design (wind_next, gust_next,
gust3max_next, dry_wind_next, psps_wind_next, dry_streak_next, precip3_next,
precip30_next) — the "high wind on dry fuel" pattern the utility itself uses.

Honest framing, stated in the artifact and in DECISIONS:
  - PG&E-wide windows are used as the label; we do NOT pretend to know whether
    Alameda itself de-energized those days.
  - n is small by construction (2024 fold trains on ~2021-2023's window days;
    2025 fold likewise). The head is a proof-of-concept, not a safety device.
  - Comparison is against the app's hand rule (dry_streak>=7 AND gust>=40).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score

from config import FILES, TEST_YEARS, REPORT, PROC, RAW
from model import add_features, daily_totals, weather_df, TH, catch_rate

PSPS_FEATS = ["wind_next", "gust_next", "gust3max_next", "dry_wind_next", "psps_wind_next",
              "dry_streak_next", "precip3_next", "precip30_next"]


def load_windows():
    df = pd.read_csv(RAW / "psps_events.csv")
    df = df[(df["iou"] == "PGE") & (df["de_energization_status"] == "Yes")].copy()
    df["start"] = pd.to_datetime(df["de_energization_starting_date"], unit="ms", errors="coerce")
    df["end"] = pd.to_datetime(df["full_restoration_date"], unit="ms", errors="coerce")
    df = df[df["start"].notna()]
    df = df[df["start"].dt.year <= 2025]     # 2026 events are outside the archive
    wins = [(r["start"], r["end"] if pd.notna(r["end"]) else r["start"] + pd.Timedelta(days=1),
             r["event_name"]) for _, r in df.iterrows()]
    return wins


def label_days(idx, wins):
    out = pd.Series(False, index=idx)
    for s, e, _ in wins:
        out.loc[(idx >= s.normalize()) & (idx <= e.normalize())] = True
    return out


def hand_rule(row) -> bool:
    return (row["dry_streak_next"] >= 7) and (row["gust_next"] >= 40)


def r(x):
    return round(float(x), 4)


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    wins = load_windows()
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
    g = g.assign(psps=label_days(g.index, wins))
    print(f"PSPS window days 2018-2025: {int(g['psps'].sum())}")

    res = dict(experiment="2.6 PSPS watch head",
               label="issue-day labels; era-anchored folds 2024<-2021-23, 2025<-2022-24; "
                     "dry-wind features; PG&E-wide windows as the label (no Alameda-specific claim)",
               windows=[{"start": s.strftime("%Y-%m-%d"), "end": e.strftime("%Y-%m-%d"),
                         "name": n} for s, e, n in wins],
               per_year={},
               comparison={})
    for ty in TEST_YEARS:
        hist = g[(g.index.year < ty) & (g.index.year >= ty - 3)]
        h = hist[hist["target"].notna() & hist["psps"].notna()]
        te = g[g.index.year == ty]
        usable = [f for f in PSPS_FEATS if h[f].notna().any()]
        lr = LogisticRegression(max_iter=2000, class_weight="balanced", random_state=0)
        lr.fit(h[usable].fillna(h[usable].median()), h["psps"].astype(int))
        prob = pd.Series(lr.predict_proba(te[usable].fillna(h[usable].median()))[:, 1],
                         index=te.index)
        te = te.assign(psps_prob=prob)
        p_te = te["psps"].astype(int)
        ap = float(average_precision_score(p_te, prob)) if p_te.sum() else None
        # hand-rule recall on the same window
        rule = te.apply(hand_rule, axis=1)
        rule_pos = int(rule.sum())
        rule_hit = int((rule & te["psps"]).sum())
        # precision/recall at 5 flagged days per season
        top5 = prob.nlargest(5).index
        top5_hit = int(te.loc[top5, "psps"].sum())
        res["per_year"][str(ty)] = dict(
            window_days=int(p_te.sum()),
            avg_precision=r(ap) if ap is not None else None,
            rule_flagged=rule_pos, rule_hits=rule_hit,
            top5_hits=top5_hit,
            window_recall_top5=r(top5_hit / p_te.sum()) if p_te.sum() else None,
            notes="rule = dry_streak>=7 & gust_next>=40 km/h")
        res["comparison"][str(ty)] = dict(hand_rule_hits=rule_hit, head_top5_hits=top5_hit)
        print(str(ty), json.dumps(res["per_year"][str(ty)], indent=2))
    (REPORT / "psps_head.json").write_text(json.dumps(res, indent=1))
    print("\nwrote report/psps_head.json")


if __name__ == "__main__":
    main()
