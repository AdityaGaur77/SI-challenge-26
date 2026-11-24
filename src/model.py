"""Train + validate the next-day outage model for Alameda County via a rolling hold-out.

  python src/model.py

Reads  data/processed/eaglei_alameda_{2014..2025}.csv, weather.csv, empower_zip.csv
Writes report/{metrics.json, pred_vs_actual.png, zip_priority.csv} and src/model.pkl

Honesty rule (the project's heart): most county-days have small background outages, and
storm days are rare, so we never report a bare "accuracy". Each test year is predicted by
a model trained ONLY on earlier years (rolling hold-out), and we report event-catch of the
top-10 / top-30 predicted risk days vs a month-of-year climatology baseline.
"""
import json, pickle
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

from config import PROC, REPORT, EVENT_THRESHOLD, HOME_ZIPS, FIPS, FILES, TEST_YEARS

TH = EVENT_THRESHOLD
FEATS = ["peak_lag0", "peak_lag1", "peak_lag2", "peak_lag6", "roll7_mean", "roll7_max",
         "hours_t", "hours_roll7_mean", "doy_sin", "doy_cos",
         "wind_next", "gust_next", "precip_next", "tmax_next", "tmin_next",
         "gust3max_next", "precip3_next", "wet_wind_next", "dry_wind_next",
         "precip30_next", "dry_streak_next", "psps_wind_next"]
WFEATS = [f for f in FEATS if f.endswith("_next") or f in ("doy_sin", "doy_cos")]
WXCOLS = ("wind", "gust", "precip", "tmax", "tmin")


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Frame indexed by date with columns [peak, hours_out] + same-day weather.

    Knowledge discipline: row t uses outage records through END of day t (a real
    planner issuing tomorrow's forecast knows today's final tally) and tomorrow's
    weather only via *_next columns (a public forecast exists). Target = peak(t+1).
    """
    g = df.copy()
    for k in (0, 1, 2, 6):
        g[f"peak_lag{k}"] = g["peak"].shift(k)   # lag0 = today's final peak — known at issue time
    g["roll7_mean"], g["roll7_max"] = (g["peak"].rolling(7, min_periods=1).mean(),
                                       g["peak"].rolling(7, min_periods=1).max())
    g["hours_t"] = g["hours_out"]
    g["hours_roll7_mean"] = g["hours_out"].rolling(7, min_periods=1).mean()
    for w in WXCOLS:
        g[f"{w}_next"] = g[w].shift(-1)
    g["gust3max_next"] = g["gust"].shift(-1).rolling(3, min_periods=1).max()    # 48h gust envelope
    g["precip3_next"] = g["precip"].shift(-1).rolling(3, min_periods=1).sum()   # saturated-soil window
    g["wet_wind_next"] = g["gust_next"] * g["precip3_next"]                    # tree-fall driver
    g["dry_wind_next"] = g["gust_next"] * (g["precip3_next"] < 2)              # PSPS-style high & dry
    dry = (g["precip"] < 1.0).astype(int)
    g["dry_streak_next"] = dry.groupby((1 - dry).cumsum()).cumsum().shift(-1)   # fuel dryness ending day+1
    g["precip30_next"] = g["precip"].shift(-1).rolling(30, min_periods=1).sum() # seasonal fuel moisture
    g["psps_wind_next"] = g["gust_next"] * g["dry_streak_next"]                # high wind over dry fuels
    g["doy_sin"], g["doy_cos"] = np.sin(2 * np.pi * g.index.day_of_year / 365.25), \
                                 np.cos(2 * np.pi * g.index.day_of_year / 365.25)
    g["dow"] = g.index.day_of_week
    g["target"] = g["peak"].shift(-1)            # what we must predict for row t
    return g


def issue_day_row(g: pd.DataFrame, run_date, cols) -> pd.DataFrame:
    """The 1-row feature frame a planner scores on `run_date` (the ISSUE day).

    Row t's *_next columns hold tomorrow's forecast (what the model was trained on).
    The TARGET-day row (t+1) has those columns NaN past the end of the frame, so
    scoring it silently degrades to a seasonality-only prediction. Every live path
    must go through this helper so app and daily log cannot drift apart.
    """
    ts = pd.Timestamp(run_date)
    if ts not in g.index:
        raise RuntimeError(f"issue_day_row: no feature row for issue day {ts.date()}")
    row = g.loc[[ts]].reindex(columns=list(cols))
    # Check the DIRECT one-day forecast columns. Rolling *_next features (gust3max,
    # precip3, precip30) borrow earlier rows' values, so they are NOT NaN on the last row.
    direct = [f"{w}_next" for w in WXCOLS if f"{w}_next" in cols]
    if direct and row[direct].isna().values.all():
        raise RuntimeError(f"issue_day_row: {ts.date()} has no forecast (direct *_next all NaN)")
    return row


MODEL_PKL = Path(__file__).resolve().parent / "model.pkl"


def _atomic_pickle(obj, path) -> None:
    """Write to a temp file, then rename: a crash mid-dump cannot corrupt the frozen model."""
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(pickle.dumps(obj))
    tmp.replace(path)


def daily_totals(files, tag="alameda"):
    d = pd.concat(pd.read_csv(PROC / f"eaglei_{tag}_{y}.csv") for y in files)
    d["date"] = pd.to_datetime(d["ts"]).dt.normalize()
    d["customers"] = pd.to_numeric(d["customers"], errors="coerce")     # sparse files have blanks
    g = d.groupby("date")["customers"].agg(peak="max", samples="count")
    g["hours_out"] = d[d["customers"] > 500].groupby("date")["customers"].size()
    # EAGLE-I has calendar holes (155 county-days in 2018, a few later). Reindex so a
    # row's target and weather are always the TRUE next calendar day; on hole days the
    # peak stays NaN (honest unknown) and add_features' min_periods=1 rollers keep a
    # single miss from cascading NaN through the weekly means.
    return g.reindex(pd.date_range(g.index.min(), g.index.max(), freq="D"))


def weather_df(path=PROC / "weather.csv"):
    w = pd.read_csv(path)
    w["date"] = pd.to_datetime(w.pop("time"))
    w = w.rename(columns=dict(zip(["wind_speed_10m_max", "wind_gusts_10m_max", "precipitation_sum",
                                   "temperature_2m_max", "temperature_2m_min"], WXCOLS)))
    return w.set_index("date")[list(WXCOLS)]


def catch_rate(actual: pd.Series, pred: pd.Series, top, th=TH):
    """(events, hits, catch-rate, top predicted days) — share of event days captured."""
    n_ev = int((actual >= th).sum())
    best = list(pred.nlargest(top).index)
    hits = int(sum(actual.loc[d] >= th for d in best))
    return n_ev, hits, hits / max(n_ev, 1), best


def fold(year, g):
    """Train on the three reporting-comparable years before `year`; score `year`.

    EAGLE-I's per-utility coverage changed around 2023 (2023 renames the outage
    column to `sum` and adds rows). Pre-2023 winters under-record mid-level events
    (2019-02-13: gust 103 mph + 100 mm rain -> only 569 out; not physical for this
    tripod box). Anchoring training on the recent era is the honest fix, and the
    era choice is stated in the report's "data limitations" section.
    """
    hist = g[(g.index.year < year) & (g.index.year >= year - 3)]
    h = hist[hist["target"].notna()]                # mask X and y with the same rows
    if len(h) < 60:                                 # a fold needs ~2 months of storm context
        raise RuntimeError(f"fold({year}): only {len(h)} usable training rows")
    te = g[g.index.year == year]
    if te.empty or not te["target"].notna().any():
        raise RuntimeError(f"fold({year}): test year has {len(te)} usable rows — nothing to score")
    usable = [f for f in FEATS if h[f].notna().any()]      # a dead feed must not kill training
    usable_w = [f for f in WFEATS if h[f].notna().any()]
    y = h["target"].values
    is_ev = (y >= TH).astype(int)
    # Tiny 3-year window => memorization risk. Clamp tree width/leaves so the
    # probability surface stays smooth (fixes the flat 0.997-probability top-15).
    soft = dict(learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20,
                random_state=0, early_stopping=False)
    reg = HistGradientBoostingRegressor(max_iter=600, learning_rate=0.05, max_leaf_nodes=15,
                                        min_samples_leaf=15, random_state=0, early_stopping=False)
    reg.fit(h[usable], np.log1p(np.clip(y, 0, None)), sample_weight=np.where(is_ev, 5, 1.0))  # heavy tail
    clf = HistGradientBoostingClassifier(max_iter=600, **soft)
    clf.fit(h[usable], is_ev, sample_weight=np.where(is_ev, 10, 1.0))     # storms are the decision days
    clfw = HistGradientBoostingClassifier(max_iter=600, **soft)
    clfw.fit(h[usable_w], is_ev, sample_weight=np.where(is_ev, 10, 1.0))  # weather-only: sees cold starts
    acts, ok = te["target"], te["target"].notna()
    pred = pd.Series(np.expm1(reg.predict(te[usable])), index=te.index)
    prob = pd.Series(np.maximum(clf.predict_proba(te[usable])[:, 1],
                                clfw.predict_proba(te[usable_w])[:, 1]), index=te.index)
    base = pd.Series(h.assign(ev=is_ev).groupby(h.index.month)["ev"]
                     .mean().reindex([d.month for d in te.index]).values, index=te.index)
    return pd.DataFrame({"actual": acts, "predicted": pred, "probability": prob,
                         "baseline": base, "persistence": te["peak"]})[ok], \
        dict(reg=reg, clf=clf, clfw=clfw, usable=usable, usable_w=usable_w)


def bl(acts, s, tag):
    """Catch rates for any ranker at both cut sizes."""
    return {f"{tag}10": round(catch_rate(acts, s, 10)[2], 3),
            f"{tag}30": round(catch_rate(acts, s, 30)[2], 3)}


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
    panels, fits, years_info, fold_hits = [], {}, [], []

    for ty in TEST_YEARS:
        df, m = fold(ty, g)
        # Watchlist = expected impact (regression head). Detection = storm classifier.
        # The bake-off (src/rankopts.py) settled this: impact-ranking catches more
        # storm days than any probability blend, and the classifier still earns its
        # keep as the alerting layer (see det-rows in metrics).
        df["score"] = df["predicted"]
        acts = df["actual"]
        n_ev, _, c10, bt10 = catch_rate(acts, df["score"], 10)
        _, _, c30, bt30 = catch_rate(acts, df["score"], 30)
        stats = {**bl(acts, df["baseline"], "climatology"),     # planner's calendar
                 **bl(acts, df["persistence"], "persist"),      # "yesterday was bad"
                 **bl(acts, df["probability"], "det")}          # detection-layer view
        err = (acts - df["predicted"]).abs()
        storm = acts >= TH
        years_info.append(dict(year=ty, test_days=int(len(df)), event_days=n_ev,
                               catch10=round(c10, 3), catch30=round(c30, 3),
                               catch5k10=round(catch_rate(acts, df["score"], 10, 5_000)[2], 3),
                               catch5k30=round(catch_rate(acts, df["score"], 30, 5_000)[2], 3), **stats,
                               mae=int(round(err.mean(), 0)), rmse=int(round(float(np.sqrt((err ** 2).mean())), 0)),
                               mae_storm=int(round(err[storm].mean(), 0)) if storm.any() else None,
                               peak_median=int(acts.median()), peak_p90=int(acts.quantile(.9))))
        fold_hits.append([d for d in df.index[storm] if d in set(bt10) | set(bt30)])
        panels.append(df)
        fits[ty] = m

    all_df = pd.concat(panels)
    acts, score = all_df["actual"], all_df["score"]
    n_ev, _, p10, pbt = catch_rate(acts, score, 10)
    _, _, p30, pbt30 = catch_rate(acts, score, 30)
    err = (acts - all_df["predicted"]).abs()
    ev_all = set(all_df.index[acts >= TH])
    caught = {d for d in ev_all if d in set(pbt) | set(pbt30)}
    res = dict(threshold=TH, test_years=list(TEST_YEARS), test_days=int(len(all_df)),
               event_days=n_ev, catch10=round(p10, 3), catch30=round(p30, 3),
               catch5k10=round(catch_rate(acts, score, 10, 5_000)[2], 3),
               catch5k30=round(catch_rate(acts, score, 30, 5_000)[2], 3),
               persist5k10=round(catch_rate(acts, all_df["persistence"], 10, 5_000)[2], 3),
               persist5k30=round(catch_rate(acts, all_df["persistence"], 30, 5_000)[2], 3),
               **{**bl(acts, all_df["baseline"], "climatology"), **bl(acts, all_df["persistence"], "persist"),
                  **bl(acts, all_df["probability"], "det")},
               mae=int(round(err.mean(), 0)), rmse=int(round(float(np.sqrt((err ** 2).mean())), 0)),
               peak_median=int(acts.median()), peak_p90=int(acts.quantile(.9)),
               per_year=years_info,
               hit_days=[d.strftime("%Y-%m-%d") for d in sorted(caught)],
               missed_days=[d.strftime("%Y-%m-%d") for d in sorted(ev_all - caught)],
               risk_scale=[round(float(q), 4) for q in np.quantile(score, (0.5, 0.9))])
    (REPORT / "metrics.json").write_text(json.dumps(res, indent=1))
    m = fits[TEST_YEARS[-1]]
    _atomic_pickle(dict(reg=m["reg"], clf=m["clf"], clfw=m["clfw"], feats=FEATS, wfeats=WFEATS,
                     fips=FIPS, risk_scale=res["risk_scale"],
                     trained_at=datetime.now(timezone.utc).isoformat(timespec="seconds")),
                  MODEL_PKL)

    # ZIP priority table: who to pre-stage for, ranked by measured demand
    z = pd.read_csv(PROC / "empower_zip.csv").drop_duplicates("Zip_Code")
    z = z.sort_values("Power_Dependent_Devices_DME", ascending=False).reset_index(drop=True)
    total = z["Power_Dependent_Devices_DME"].sum()
    z["share_pct"] = (z["Power_Dependent_Devices_DME"] / total * 100).round(2)
    z["cum_pct"] = z["share_pct"].cumsum().round(1)
    z["action"] = np.where(z.index < 5, "PRE-PRIMARY", "")
    z["home_zip"] = np.where(z["Zip_Code"].astype(str).isin(HOME_ZIPS), "Tri-Valley", "")
    z.to_csv(REPORT / "zip_priority.csv", index=False)

    # The money chart: both hold-out years, predicted vs actual next-day peak
    fig, axs = plt.subplots(len(panels), 1, figsize=(11, 3.2 * len(panels)), sharey=True)
    axs = np.atleast_1d(axs)
    for ax, df, info, hit in zip(axs, panels, years_info, fold_hits):
        df[["actual", "predicted"]].plot(ax=ax, lw=1, color=["#333", "#e68511"])
        ax.axhline(TH, color="red", ls="--", lw=1)
        ax.scatter(hit, df.loc[hit, "actual"], s=45, color="green", zorder=5, label="caught event")
        ax.set_yscale("symlog", linthresh=500)
        ax.set_title(f"{info['year']} hold-out — catch top-10 {info['catch10']:.0%} / "
                     f"top-30 {info['catch30']:.0%} (clim {info['climatology10']:.0%}/{info['climatology30']:.0%}) · "
                     f"events {info['event_days']}", fontsize=9)
        ax.set_ylabel("customers out (log)")
        ax.legend(loc="best", fontsize=8)
    plt.tight_layout(); plt.savefig(REPORT / "pred_vs_actual.png", dpi=130)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
