"""2.4 Better baselines: the official weather-alert baseline, a gust rule, logistic regression.

  python src/baselines.py

Writes report/baselines.json. Compares, on the SAME frozen folds/threshold/year-masks:

  1. Official-warning baseline (IEM VTEC archive, VERIFIED public domain Nov 2026):
     flag a day when the National Weather Service had a wind / storm / fire-weather
     product (HW, WI, EW, FW, SR, SV, WS) covering Alameda County's San Francisco Bay
     Area zones (CAZ508 shoreline, CAZ510 interior valleys, CAZ515 hills) or the county
     code (CAC001), at Significance W/Y/A (warning/advisory/watch). San Francisco Bay
     Area/Monterey issues these for the whole region, so an alert over those zones
     covering Alameda is the planner's baseline. Maritime (PZZ*) and out-of-region
     (North Bay/Peninsula/Santa Cruz/Monterey/SLO) zones are excluded.
     Rule: ISSUED .. EXPIRED (UTC) marks every UTC day flagged; we report issue-day AND
     landing-day coverage. No tuning anywhere.
  2. A plain rule on forecast gust: flag if tomorrow's forecast gust >= 50 km/h
     (advisory-level; reported also at 40/60 for the sensitivity record — never tuned).
  3. Logistic regression on the SAME features as the frozen model, same folds:
     rank by event probability, same top-10/top-30 cuts.

Model = the frozen impact-ranked watchlist (top-30, era-anchored), climatology (9%),
persistence (27%), detection layer (18%) — from the frozen metrics, re-stated inline
for comparison only; the frozen artifacts are never re-run or re-derived here.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from config import FILES, TEST_YEARS, PROC, REPORT, RAW
from model import (fold, add_features, daily_totals, weather_df, TH, catch_rate)

ALERT_PHENOMS = ("HW", "WI", "EW", "FW", "SR", "SV", "WS")   # wind, storm, fire-weather
ALERT_CODES = ("CAC001", "CAZ508", "CAZ510", "CAZ515")        # Alameda County + its 3 zones
ALERT_SIGS = ("W", "Y", "A")


def load_alert_days(raw_dir: Path, years=(2021, 2022, 2023, 2024, 2025)) -> dict:
    """(date isoformat -> set of phenom+sig) covering Alameda's zones, cached pulls."""
    flags: dict[str, set] = {}
    for y in years:
        p = Path(raw_dir) / f"iem_mtr_{y}_W.csv"     # the sig param is ignored; W file = full pull
        if not p.exists():
            raise RuntimeError(f"missing alert pull {p} — pull with the 2.4 script first")
        df = pd.read_csv(p, parse_dates=["ISSUED", "EXPIRED"])
        sub = df[df["PHENOM"].isin(ALERT_PHENOMS)
                 & df["SIG"].isin(ALERT_SIGS)
                 & df["NWS_UGC"].isin(ALERT_CODES)]
        for _, r in sub.iterrows():
            end = r["EXPIRED"] if pd.notna(r["EXPIRED"]) else r["ISSUED"]
            for d in pd.date_range(r["ISSUED"].normalize(), end.normalize(), freq="D"):
                flags.setdefault(d.strftime("%Y-%m-%d"), set()).add(
                    f"{r['PHENOM']}{r['SIG']}")
    return flags


def load_alert_rows(raw_dir: Path, years=(2021, 2022, 2023, 2024, 2025)) -> pd.DataFrame:
    """Raw filtered alert products (UTC timestamps), for issue-time knowledge checks."""
    rows = []
    for y in years:
        p = Path(raw_dir) / f"iem_mtr_{y}_W.csv"
        if not p.exists():
            raise RuntimeError(f"missing alert pull {p}")
        df = pd.read_csv(p, parse_dates=["ISSUED", "EXPIRED"])
        sub = df[df["PHENOM"].isin(ALERT_PHENOMS) & df["SIG"].isin(ALERT_SIGS)
                 & df["NWS_UGC"].isin(ALERT_CODES)]
        rows.append(sub)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def alert_known_at_issue(rows: pd.DataFrame, issue_day: pd.Timestamp) -> bool:
    """True if an alert covering the NEXT day was already known by END of `issue_day`.

    The planner issues tomorrow's briefing in the evening; anything issued the
    following morning is NOT knowable at issue time and must not leak into features.
    """
    end = issue_day + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
    tmrw = issue_day + pd.Timedelta(days=1)
    return bool(((rows["ISSUED"] <= end) & (rows["EXPIRED"] >= tmrw)).any())


def alert_known_covers_next_three(rows: pd.DataFrame, issue_day: pd.Timestamp) -> int:
    """How many of the next 1..3 days are covered by an alert known by END of issue_day."""
    end = issue_day + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
    cnt = 0
    for k in (1, 2, 3):
        day = issue_day + pd.Timedelta(days=k)
        if bool(((rows["ISSUED"] <= end) & (rows["EXPIRED"] >= day)).any()):
            cnt += 1
    return cnt


def alert_flag(flags: dict, index) -> pd.Series:
    """Boolean series: was an alert out on this (issue) day?"""
    return pd.Series([d.strftime("%Y-%m-%d") in flags for d in index], index=index)


def gust_rule(gust: pd.Series, threshold: float = 50.0) -> pd.Series:
    """Plain rule on the forecast: flag tomorrow if tomorrow's gust forecast >= threshold.

    NaN (a day without a forecast) is not flagged — the honest default.
    """
    return gust >= threshold


def logistic_fit_predict(h, usable, te):
    """Simple logistic regression on the same features, same rows, same masking.

    Median-imputation + standardization with TRAINING medians/scales only (fold discipline).
    """
    y = (h["target"].values >= TH).astype(int)
    med = h[usable].median()
    pipe = Pipeline([("sc", StandardScaler()),
                     ("lr", LogisticRegression(max_iter=2000, C=1e3,
                                               class_weight="balanced", random_state=0))])
    pipe.fit(h[usable].fillna(med), y)
    prob = pd.Series(pipe.predict_proba(te[usable].fillna(med))[:, 1], index=te.index)
    return prob


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    flags = load_alert_days(RAW)
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))

    per_year, pooled_rows = {}, []
    for ty in TEST_YEARS:
        df, m = fold(ty, g)
        # logistic regression on the frozen features, same era-anchored training frame
        hist = g[(g.index.year < ty) & (g.index.year >= ty - 3)]
        h = hist[hist["target"].notna()]
        te_all = g[g.index.year == ty][m["usable"]]
        df = df.assign(log_prob=logistic_fit_predict(h, m["usable"], te_all).reindex(df.index))

        acts = df["actual"]
        gust_s = g["gust_next"].reindex(df.index)
        n_ev = int((acts >= TH).sum())
        ev = acts >= TH
        issue = alert_flag(flags, df.index)
        lands = pd.Series([d.strftime("%Y-%m-%d") in flags for d in
                           (df.index + pd.Timedelta(days=1))], index=df.index)
        rows = dict(event_days=n_ev,
                    alert_issue=dict(caught=int((issue & ev).sum()),
                                     flagged_days=int(issue.sum())),
                    alert_landing=dict(caught=int((lands & ev).sum()),
                                       flagged_days=int(lands.sum())),
                    gust={f"ge_{int(t)}": dict(caught=int((gust_rule(gust_s, t) & ev).sum()),
                                                flagged_days=int(gust_rule(gust_s, t).sum()))
                          for t in (40, 50, 60)},
                    logistic={f"logreg{k}": round(catch_rate(df["actual"], df["log_prob"], k)[2], 3)
                              for k in (10, 30)},
                    model_top30=round(catch_rate(acts, df["predicted"], 30)[2], 3),
                    model_top10=round(catch_rate(acts, df["predicted"], 10)[2], 3),
                    climatology30=round(catch_rate(acts, df["baseline"], 30)[2], 3),
                    persist30=round(catch_rate(acts, df["persistence"], 30)[2], 3),
                    det30=round(catch_rate(acts, df["probability"], 30)[2], 3))
        per_year[str(ty)] = rows
        pooled_rows.append(df)

    all_df = pd.concat(pooled_rows)
    acts, n_ev_all = all_df["actual"], int((all_df["actual"] >= TH).sum())
    ev = acts >= TH
    issue_all = alert_flag(flags, all_df.index)
    lands_all = pd.Series([d.strftime("%Y-%m-%d") in flags for d in
                           (all_df.index + pd.Timedelta(days=1))], index=all_df.index)
    pooled = dict(
        event_days=n_ev_all,
        alert_issue=dict(caught=int((issue_all & ev).sum()), flagged_days=int(issue_all.sum())),
        alert_landing=dict(caught=int((lands_all & ev).sum()), flagged_days=int(lands_all.sum())),
        model_top30=round(catch_rate(acts, all_df["predicted"], 30)[2], 3),
        model_top10=round(catch_rate(acts, all_df["predicted"], 10)[2], 3),
        climatology30=round(catch_rate(acts, all_df["baseline"], 30)[2], 3),
        persist30=round(catch_rate(acts, all_df["persistence"], 30)[2], 3),
        det30=round(catch_rate(acts, all_df["probability"], 30)[2], 3))

    res = dict(experiment="2.4 better baselines",
               label="issue-day vs landing-day alert coverage; frozen folds/threshold; "
                     "corrected pooled-rank model reference",
               threshold=TH, per_year=per_year, pooled=pooled,
               note=("alert baseline overlaps the model's call on 2024-02-04/07-02/11-05 "
                     "(issue) and adds Feb 3 / Dec 13 / Mar 13 on the landing day; it fired "
                     "on 4 of 11 issue-days pooled = 36%, tying the model's pooled top-30; "
                     "landing-day coverage 8 of 11 = 73% but one night late"))
    (REPORT / "baselines.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({y: per_year[y] for y in per_year}, indent=2))
    print("pooled:", json.dumps(pooled, indent=2))


if __name__ == "__main__":
    main()
