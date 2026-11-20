"""Part B7: the one clean final test on the 12 NEW counties (pre-registered 2026-11-13).

  python src/b7_compare.py

Protocol is locked in DECISIONS.md (2026-11-13, Part B7). Every method is ranked on the
same county-days with real as-issued previous-day-1 forecasts for test rows, era-anchored
3-year folds, equal flag budgets k=10/15/30/50, pooled event catch, bootstrap + paired
McNemar. 2024 AND 2025 are both clean for these 12 counties (never evaluated per county).
Frames reported separately: (a) LOCO-pooled (train on the other 15 counties), (b) the
per-county frozen design applied to the new county. The ship/adopt decision is the user's,
after seeing this table.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

import fairtest as ft
import one_model as om
from config import FILES, PROC, RAW, REPORT
from model import (FEATS, TH, WFEATS, add_features, catch_rate, daily_totals,
                   weather_df)
from leadtime import add_features_lead
from realforecast import combine_observed_and_forecast, daily_from_hourly, fold_real

NEW = ["kern", "marin", "monterey", "nevada", "placer", "plumas",
       "sacramento", "sanfrancisco", "sanjoaquin", "sanmateo", "santacruz", "solano"]
ALL16 = ["alameda", "contracosta", "kern", "marin", "monterey", "nevada",
         "placer", "plumas", "sacramento", "sanfrancisco", "sanjoaquin",
         "sanmateo", "santaclara", "santacruz", "solano", "sonoma"]
FIPS = {"alameda": "06001", "contracosta": "06013", "kern": "06029", "marin": "06041",
        "monterey": "06053", "nevada": "06057", "placer": "06061", "plumas": "06063",
        "sacramento": "06067", "sanfrancisco": "06075", "sanjoaquin": "06077",
        "sanmateo": "06081", "santaclara": "06085", "santacruz": "06087",
        "solano": "06095", "sonoma": "06097"}
WARN = {
    "kern": {"CAZ309", "CAZ310", "CAZ313", "CAZ314", "CAZ315", "CAZ316", "CAZ332", "CAZ333",
             "CAZ334", "CAZ335", "CAZ336", "CAZ337", "CAZ338", "CAZ339"},
    "marin": {"CAZ502", "CAZ505", "CAZ506"},
    "monterey": {"CAZ516", "CAZ517", "CAZ528", "CAZ529", "CAZ530"},
    "nevada": {"CAZ131", "CAZ132", "CAZ133", "CAZ134"},
    "placer": {"CAZ131", "CAZ132", "CAZ133", "CAZ134"},
    "plumas": {"CAZ129", "CAZ130"},
    "sacramento": {"CAZ154", "CAZ157"},
    "sanfrancisco": {"CAZ006", "CAZ509"},
    "sanjoaquin": {"CAZ158", "CAZ159", "CAZ160", "CAZ161", "CAZ162"},
    "sanmateo": {"CAZ508", "CAZ509", "CAZ512"},
    "santacruz": {"CAZ512", "CAZ529"},
    "solano": {"CAZ151", "CAZ153", "CAZ155", "CAZ156"},
}
OFFICE = {"kern": "hnx", "marin": "mtr", "monterey": "mtr", "nevada": "sto",
          "placer": "sto", "plumas": "sto", "sacramento": "sto",
          "sanfrancisco": "mtr", "sanjoaquin": "sto", "sanmateo": "mtr",
          "santacruz": "mtr", "solano": "sto"}
TEST_YEARS = (2024, 2025)
BUDGETS = (10, 15, 30, 50)
ARCHIVE_START, ARCHIVE_END = "2024-01-01", "2025-12-31"


def warn_rows_for(y, office, ugc):
    p = RAW / f"iem_{office}_{y}_W.csv"
    if not p.exists():
        return None
    d = pd.read_csv(p, parse_dates=["ISSUED", "EXPIRED"])
    d = d[d["PHENOM"].isin(ft.ALERT_PHENOMS) & d["SIG"].isin(ft.ALERT_SIGS)]
    d = d[d["NWS_UGC"].isin(ugc)]
    return d


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    cust = {t: om.county_customers(t, FIPS[t]) for t in ALL16}

    # ---------- frames for every county (observed for training; forecast for test)
    # 2021-2025 only: that is all we extracted for the new counties (pre-registered era
    # scope), and uniformity across all 16 beats letting the original four counties see
    # more history than the new ones.
    FILES16 = (2021, 2022, 2023, 2024, 2025)
    frames_obs, frames_fc = {}, {}
    real_weather = {}
    for tag in ALL16:
        base = daily_totals(FILES16, tag).join(
            weather_df(PROC / f"weather_{tag}_ti.csv"), how="inner")
        frames_obs[tag] = add_features_lead(base, 1)
        if tag in NEW:
            pts = []
            for i in range(3):
                p = RAW / f"wxfc_{tag}_{i}_day1.csv"
                pts.append(daily_from_hourly(p))
            acc = pts[0].copy()
            for p in pts[1:]:
                for c in acc.columns:
                    acc[c] = np.maximum(acc[c], p[c])
            real_weather[tag] = acc[["wind", "gust", "precip", "tmax", "tmin"]].reindex(
                pd.date_range(ARCHIVE_START, ARCHIVE_END, freq="D"))
            frames_fc[tag] = add_features_lead(
                combine_observed_and_forecast(base, real_weather[tag]), 1)

    out = dict(experiment="B7 clean final test on the 12 NEW counties",
               protocol="DECISIONS 2026-11-13 Part B7 (locked before this run)",
               included=NEW, budgets=list(BUDGETS), threshold=TH,
               weather="Open-Meteo Previous Runs _previous_day1 for test rows (ti-tripods); "
                       "observed-weather training rows; era-anchored folds"
                       if all(real_weather[t] is not None for t in NEW) else "mixed: some counties missing forecast cache",
               warnings={}, per_county={}, pooled={}, generated_at=pd.Timestamp.now("UTC").isoformat())

    # warning flags per county — any office file that is cached AND passes the
    # integrity check is used; otherwise the warning baseline is marked absent for
    # that county (the overlap office list is recorded in the run output).
    warn_by_county = {}
    for tag in NEW:
        off = OFFICE[tag]
        rows = [warn_rows_for(y, off, WARN[tag]) for y in range(2021, 2026)]
        rows = [r for r in rows if r is not None and not r.empty]
        if not rows:
            warn_by_county[tag] = None
            out["warnings"][tag] = (
                f"not available — IEM watchwarn.py ({off}) did not produce a non-empty "
                f"file from this IP (see DECISIONS 2026-11-13 for the outage); "
                f"baseline not run, not faked")
            continue
        warn_by_county[tag] = pd.concat(rows, ignore_index=True)
        out["warnings"][tag] = (f"{off} office; {len(warn_by_county[tag])} wind/storm/"
                                 f"fire-weather products in registered zones 2021-2025")

    # ---------- per-county test rows + forecast features
    for tag in NEW:
        g_obs, g_fc = frames_obs[tag], frames_fc[tag]
        for ty in TEST_YEARS:
            df = fold_real(ty, g_obs, g_fc)                 # per-county frozen fold
            # warnings (as in fairtest: issue-day known products covering t+1)
            wr = warn_by_county[tag]
            df["gust"] = g_fc.loc[df.index, "gust_next"]
            if wr is not None:
                df = ft.add_warnings(df, wr)
            else:
                df["warning"] = 0
                df["warning_score"] = 0.0
            # logistic (C=1e3, balanced) as in fairtest
            hist = g_obs[(g_obs.index.year < ty) & (g_obs.index.year >= ty - 3)]
            h = hist[hist["target"].notna()]
            usable = [f for f in FEATS if h[f].notna().any()]
            df["logistic"] = ft.logistic_scores(h, usable, g_fc.loc[df.index])
            # LOCO-pooled model on this county's forecast rows (shipping candidate)
            df["loco"] = _loco_predict(ty, tag, ALL16, frames_obs, frames_fc, cust, df)
            df.attrs["county"] = tag
            out.setdefault("panels", {})[f"{tag}/{ty}"] = df

    panels = {(t, y): out["panels"][f"{t}/{y}"] for t in NEW for y in TEST_YEARS}
    del out["panels"]

    methods = {"loco": "loco", "per_county_model": "predicted", "warning": "warning_score",
               "gust": "gust", "logistic": "logistic", "persistence": "persistence",
               "climatology": "baseline"}
    for year in TEST_YEARS:
        stats = {m: {} for m in methods}
        for k in BUDGETS:
            acc = {m: dict(events=0, caught=0, flags=0) for m in methods}
            for tag in NEW:
                df = panels[(tag, year)]
                ev = df["actual"] >= TH
                events = int(ev.sum())
                for m, col in methods.items():
                    s = df[col]
                    flagged = ft.top_k(s, k, df["warning"] == 1 if m == "warning" else None)
                    acc[m]["events"] += events
                    acc[m]["caught"] += int(sum(d in flagged for d in df.index[ev]))
                    acc[m]["flags"] += len(flagged)
            for m in methods:
                stats[m][k] = dict(events=acc[m]["events"], caught=acc[m]["caught"],
                                   catch=round(acc[m]["caught"] / acc[m]["events"], 4)
                                   if acc[m]["events"] else None,
                                   flags_per_county_year=round(acc[m]["flags"] / len(NEW), 2))
        out["pooled"][str(year)] = stats
    # pooled over both years at k=30 (the pre-registered decision cut)
    out["both_years_k30"] = {}
    E = []
    for tag in NEW:
        for year in TEST_YEARS:
            df = panels[(tag, year)]
            ev = df["actual"] >= TH
            if ev.sum() == 0:
                continue
            for d in df.index[ev]:
                d_rec = {"county": tag, "date": str(d.date()), "actual": int(df.loc[d, "actual"])}
                for m, col in methods.items():
                    flagged = ft.top_k(df[col], 30, df["warning"] == 1 if m == "warning" else None)
                    d_rec[f"caught_{m}"] = int(d in flagged)
                E.append(d_rec)
    ev_df = pd.DataFrame(E)
    for m in methods:
        a = ev_df[f"caught_{m}"].values
        out["both_years_k30"][m] = dict(
            n_events=int(len(a)),
            catch=round(a.mean(), 4),
            ci=ft.bootstrap_ci(a))
    for m in ("loco", "per_county_model", "logistic", "warning", "gust"):
        a = ev_df[f"caught_{m}"].values
        for base in ("logistic", "warning"):
            if m == base:
                continue
            b = ev_df[f"caught_{base}"].values
            out["both_years_k30"][f"{m}_vs_{base}"] = dict(
                diff=round(a.mean() - b.mean(), 4), ci=ft.paired_ci(a, b),
                mcnemar=ft.mcnemar(a, b))
    (REPORT / "b7.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["pooled"], indent=1))
    print("\n=== both years pooled (k=30) ===")
    print(json.dumps(out["both_years_k30"], indent=1))


def _loco_predict(year, leave, all16, frames_obs, frames_fc, cust, test_df):
    """LOCO-pooled model prediction on the LOCO county's FORECAST rows (the shipping
    candidate). Refit per leave per year; training rows from the other 15 counties
    (observed weather); target = share of county customers out; test features come from
    the county's as-issued forecast frame — same construction as one_model.fold_one."""
    train_tags = [t for t in all16 if t != leave]
    hist = []
    for t in train_tags:
        h = frames_obs[t][(frames_obs[t].index.year < year)
                          & (frames_obs[t].index.year >= year - 3)]
        h = h[h["target"].notna()].copy()
        h["log_cust"] = np.log(cust[t])
        h["usual_log"] = om.usual_log_of(frames_obs[t], year)
        h["y_share"] = h["target"] / cust[t]
        hist.append(h)
    h = pd.concat(hist)
    usable = [f for f in FEATS if h[f].notna().any()] + ["log_cust", "usual_log"]
    y = h["y_share"].values
    y_ev = h["target"].values >= TH
    soft = dict(learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20,
                random_state=0, early_stopping=False)
    reg = HistGradientBoostingRegressor(max_iter=600, learning_rate=0.05, max_leaf_nodes=15,
                                        min_samples_leaf=15, random_state=0,
                                        early_stopping=False)
    reg.fit(h[usable], np.log1p(np.clip(y, 0, None)),
            sample_weight=np.where(y_ev, 5, 1.0))
    te = frames_fc[leave][frames_fc[leave].index.year == year].copy()
    te = te[te.index.isin(test_df.index)]
    te["log_cust"] = np.log(cust[leave])
    te["usual_log"] = om.usual_log_of(frames_obs[leave], year)
    pred = pd.Series(np.expm1(reg.predict(te[usable])) * cust[leave], index=te.index)
    return pred.reindex(test_df.index)


if __name__ == "__main__":
    main()
